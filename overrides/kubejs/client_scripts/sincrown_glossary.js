// A versionless options.txt can go through the old numeric LWJGL data fixer.
// Recover only the pack keys on a fresh profile. Never reapply after a reset.
(() => {
  const Minecraft = Java.loadClass('net.minecraft.client.Minecraft')
  const Screen = Java.loadClass('net.minecraft.client.gui.screens.Screen')
  const Mapping = Java.loadClass('net.minecraft.client.KeyMapping')
  const Input = Java.loadClass('com.mojang.blaze3d.platform.InputConstants')
  const Modifier = Java.loadClass('net.neoforged.neoforge.client.settings.KeyModifier')
  const Pre = Java.loadClass('net.neoforged.neoforge.client.event.ClientTickEvent$Pre')
  const Patchouli = Java.loadClass('vazkii.patchouli.api.PatchouliAPI')
  const Id = Java.loadClass('net.minecraft.resources.ResourceLocation')
  const marker = 'kubejs/local/sincrown_keys.json'
  let stats = null

  function firstLoad(options) {
    const saved = JsonIO.read(marker)
    if (saved && saved.initialized) return
    const preset = JsonIO.read('kubejs/config/sincrown_keys.json')
    const keys = []
    for (const mapping of options.keyMappings) {
      if (preset[String(mapping.getName())]) keys.push(mapping)
    }
    if (keys.length && keys.every(mapping => mapping.isDefault())) {
      keys.forEach(mapping => {
        const code = String(preset[String(mapping.getName())])
        mapping.setKeyModifierAndCode(Modifier.NONE, Input.getKey(code))
      })
      Mapping.resetMapping()
      options.save()
    }
    JsonIO.write(marker, {initialized: true})
  }

  // SinCrown processes live_stats in Post. Leave Shift+O for its own handler.
  NativeEvents.onEvent(Pre, () => {
    const mc = Minecraft.getInstance()
    if (!stats) {
      for (const mapping of mc.options.keyMappings) {
        if (String(mapping.getName()) === 'key.sincrown.live_stats') {
          stats = mapping
          firstLoad(mc.options)
          break
        }
      }
    }
    if (!stats || !mc.player || mc.screen || mc.getOverlay() || Screen.hasShiftDown()) return
    if (!stats.consumeClick()) return
    while (stats.consumeClick()) {} // Collapse key repeat to one book opening.
    Patchouli.get().openBookEntry(Id.parse('sincrown:apocalypse_book'), Id.parse('sincrown:glossary'), 0)
  })
})()
