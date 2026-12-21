// KubeJS 2101 · server lifecycle and event bus, not a per-tick poll.
(() => {
  const WorldData = Java.loadClass('com.sincrown.data.SinWorldData')
  const Path = Java.loadClass('com.sincrown.sin.SinType')
  const Player = Java.loadClass('net.minecraft.server.level.ServerPlayer')
  const Chat = Java.loadClass('net.minecraft.network.chat.Component')
  const Started = Java.loadClass('net.neoforged.neoforge.event.server.ServerStartedEvent')
  const Login = Java.loadClass('net.neoforged.neoforge.event.entity.player.PlayerEvent$PlayerLoggedInEvent')
  const Travel = Java.loadClass('net.neoforged.neoforge.event.entity.EntityTravelToDimensionEvent')
  const Clear = Java.loadClass('com.sincrown.api.event.SinDimensionClearEvent')
  const Tier = Java.loadClass('com.sincrown.api.event.SinTierChangeEvent')
  const Resonance = Java.loadClass('com.sincrown.api.event.SinResonanceEvent')
  const notices = [ '', '',
    '§5【初蚀 · II】§d第一顶罪冕沉入暮色。花环中投下钻石，森林已听见你们的脚步。',
    '§6【双冕 · III】§e第二道裂痕横贯长夜。把两枚印记留在身侧，向最后的圣殿进军。',
    '§4【蚀天 · IV】§c天穹已无退路。八方灾厄睁开眼睛，去写下凡人的终章。' ]

  function refresh(server, oldTier) {
    const state = WorldData.get(server)
    const tier = state.tier()
    const clears = state.cleared()
    const all = clears.contains(Path.ENVY) && clears.contains(Path.GREED) && clears.contains(Path.WRATH)
    const saved = server.persistentData
    saved.putBoolean('scPackCataclysm', all || tier >= 4)
    server.runCommandSilent('function sincrown_pack:sync_tier')
    for (let n = 2; n <= 4 && n <= tier; n++) {
      const key = 'scPackAnnounced' + n
      if (!saved.getBoolean(key)) {
        if (oldTier < n) server.getPlayerList().broadcastSystemMessage(Chat.literal(notices[n]), false)
        saved.putBoolean(key, true)
      }
    }
  }
  // Startup restores state without replaying old broadcasts; reads always use the current save.
  NativeEvents.onEvent(Started, e => refresh(e.getServer(), 6))
  NativeEvents.onEvent(Tier, e => refresh(e.getServer(), e.getOldTier()))
  NativeEvents.onEvent(Clear, e => refresh(e.getServer(), e.getOldTier()))
  NativeEvents.onEvent(Login, e => {
    const player = e.getEntity()
    if (player instanceof Player) player.getServer().runCommandSilent('function sincrown_pack:sync_tier')
  })
  NativeEvents.onEvent(Travel, e => {
    if (!Platform.isLoaded('twilightforest')) return
    const player = e.getEntity()
    if (!(player instanceof Player) || String(e.getDimension().location()) !== 'twilightforest:twilight_forest') return
    if (WorldData.get(player.getServer()).tier() >= 2) return
    e.setCanceled(true)
    player.displayClientMessage(Chat.literal('世界尚未发生初度蚀变：请先通关任意一座罪冕维度，将世界堕落位阶提升至 II。'), true)
  })
  NativeEvents.onEvent(Resonance, e => {
    if (!e.isTrinity() || String(e.getPhase()) !== 'POST') return
    e.getPlayers().forEach(player => {
      const server = player.getServer()
      if (!server || !server.getPlayerList().getPlayer(player.getUUID())) return
      const id = String(player.getUUID())
      server.runCommandSilent('effect give ' + id + ' minecraft:speed 8 1 true')
      server.runCommandSilent('effect give ' + id + ' minecraft:resistance 8 0 true')
      server.runCommandSilent('execute as ' + id + ' at @s run playsound minecraft:block.beacon.activate master @s ~ ~ ~ 0.65 0.55')
      const spell = Platform.isLoaded('irons_spellbooks') ? ' · 趁魔涌拉开距离，回蓝再施法' : ''
      player.displayClientMessage(Chat.literal('§d蚀天魔涌 §f迅捷 II · 抗性 I · 8 秒' + spell), true)
    })
  })
})()
