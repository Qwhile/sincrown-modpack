PlayerEvents.loggedIn(e => {
  const p = e.player
  // World-scoped UUID marker survives death. SinCrown calls GuideBook.issue on login.
  const key = 'scPackWelcome_' + String(p.getUUID())
  if (e.server.persistentData.getBoolean(key)) return
  if (Platform.isLoaded('ftbquests') && !p.inventory.contains(Item.of('ftbquests:book'))) p.give(Item.of('ftbquests:book'))
  if (Platform.isLoaded('farmersdelight')) p.give(Item.of('farmersdelight:egg_sandwich', 4))
  e.server.persistentData.putBoolean(key, true)
  p.tell(Text.of('§5【罪冕：蚀天】§f先读《罪冕启示录》，照着虚影搭祭坛。K 学技能 · O 看攻防 · J 追踪下一步。'))
})
