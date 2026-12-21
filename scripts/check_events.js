// Run in Node, using event doubles. This does not replace an in-game smoke test.
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm')
const assert = require('node:assert/strict')
function scenario(installed) {
  const callbacks = {}, announcements = [], commands = [], gifts = [], saves = new Map()
  const server = {
    persistentData: { putBoolean: (k, v) => saves.set(k, v), getBoolean: k => !!saves.get(k) },
    getPlayerList: () => ({ broadcastSystemMessage: t => announcements.push(t), getPlayer: id => id === 'hero' }),
    runCommandSilent: cmd => commands.push(cmd)
  }
  let tier = 1, wins = []
  class Player {
    constructor(id) { this.id = id; this.inventory = { contains: () => false } }
    getUUID() { return this.id }
    getServer() { return server }
    displayClientMessage(msg) { this.msg = msg }
    give(item) { gifts.push(item) }
    tell(msg) { this.msg = msg }
  }
  const player = new Player('hero')
  const env = {
    Java: {loadClass: n => ({
      SinWorldData: { get: () => ({tier: () => tier, cleared: () => ({contains: p => wins.includes(p)})}) },
      SinType: {ENVY:1,GREED:2,WRATH:3}, Component:{literal: s => s}, ServerPlayer:Player
    }[n.split('.').pop()] || n.split('.').pop())},
    NativeEvents: {onEvent: (name, fn) => { callbacks[name] = fn }},
    Text: {of: x=>x}, Item:{of: (id,count=1)=>({id,count})}, Platform: { isLoaded: id => installed || id === 'ftbquests' },
    BlockEvents:{ rightClicked: fn=>{callbacks.block=fn} }, ItemEvents: {rightClicked: fn=>{callbacks.item=fn},entityInteracted:fn=>{callbacks.entity=fn}},
    PlayerEvents:{loggedIn:fn=>{callbacks.join=fn}},ServerEvents:{recipes:fn=>{callbacks.recipes=fn}}
  }
  const root=path.join(__dirname,'../overrides/kubejs')
  for (const dir of ['startup_scripts','server_scripts']) for (const f of fs.readdirSync(path.join(root,dir))) {
    if (f.endsWith('.js')) vm.runInNewContext(fs.readFileSync(path.join(root,dir,f),'utf8'),env,{filename:f})
  }
  const change = n => {const old=tier;tier=n;callbacks.SinTierChangeEvent({getServer:()=>server,getOldTier:()=>old})}
  const locked = fn => {
    let canceled=false
    fn({ server, player, item:{id:'cataclysm:flame_eye'},block:{id:'cataclysm:altar_of_fire'},getEntity:()=>player,
      getDimension:()=>({location:()=> 'twilightforest:twilight_forest'}),setCanceled:x=>{canceled=x},cancel:()=>{canceled=true} })
    return canceled
  }
  callbacks.ServerStartedEvent({getServer:()=>server})
  assert.equal(locked(callbacks.EntityTravelToDimensionEvent),installed)
  callbacks.join({server,player});callbacks.join({server,player});assert.equal(gifts.length,installed?2:1)
  if (!installed) {assert.equal(callbacks.item,undefined);callbacks.recipes({});return}
  assert(locked(callbacks.block));change(2);assert(!locked(callbacks.EntityTravelToDimensionEvent));assert(locked(callbacks.item))
  change(4);assert(!locked(callbacks.item));change(1);assert(locked(callbacks.item));assert(locked(callbacks.EntityTravelToDimensionEvent))
  wins=[1,2,3];callbacks.SinDimensionClearEvent({getServer:()=>server,getOldTier:()=>tier});assert(!locked(callbacks.block))
  change(4);assert.equal(announcements.length,3)
  commands.length=0
  const cast=(triple,phase)=>callbacks.SinResonanceEvent({isTrinity:()=>triple,getPhase:()=>phase,getPlayers:()=>[player,new Player('offline')]})
  cast(false,'POST');cast(true,'PRE');assert.equal(commands.length,0);cast(true,'POST');assert.equal(commands.length,3);assert(commands.every(c=>c.includes('hero')))
}
scenario(true);scenario(false);console.log('PASS mock events: restore, gates, rollback, clear alternative, announcements, trinity participants, starter kit, optional absence')
