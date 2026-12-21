// 只拦祭坛、寻路眼与唤醒交互，不删除自然生成的实体。
if (Platform.isLoaded('cataclysm')) {
  const eyes = ['mech_eye', 'monstrous_eye', 'void_eye', 'flame_eye', 'abyss_eye', 'desert_eye', 'cursed_eye', 'storm_eye']
  const offerings = ['burning_ashes', 'abyssal_sacrifice', 'necklace_of_the_desert', 'essence_of_the_storm']
  const altars = ['altar_of_fire', 'altar_of_abyss', 'altar_of_void', 'cursed_tombstone', 'goddess_statue', 'boss_respawner']
  const ritual = eyes.concat(offerings).map(id => 'cataclysm:' + id)
  const blocks = altars.map(id => 'cataclysm:' + id)
  const stop = e => {
    if (e.server.persistentData.getBoolean('scPackCataclysm')) return
    e.player.displayClientMessage(Text.of('§c灾厄仍在沉睡：先通关三罪，或将世界堕落位阶升至 IV。'), true)
    e.cancel()
  }
  BlockEvents.rightClicked(e => {
    if (blocks.includes(String(e.block.id)) || ritual.includes(String(e.item.id))) stop(e)
  })
  ItemEvents.rightClicked(e => {
    if (ritual.includes(String(e.item.id))) stop(e)
  })
  ItemEvents.entityInteracted(e => {
    const target = String(e.target.type)
    if ((target === 'cataclysm:the_harbinger' && e.item.id === 'minecraft:nether_star') ||
        (target === 'cataclysm:ancient_remnant' && e.item.id === 'cataclysm:necklace_of_the_desert')) stop(e)
  })
}
