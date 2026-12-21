ServerEvents.recipes(e => {
  if (Platform.isLoaded('irons_spellbooks')) {
    // Keep the original component-bearing spell container, replace only the cloth corners.
    e.replaceInput({ id: 'irons_spellbooks:netherite_spell_book' }, 'irons_spellbooks:magic_cloth', 'sincrown:rift_shard')
  }
  if (Platform.isLoaded('apotheosis')) {
    e.remove({ id: 'apotheosis:reforging_table' })
    e.shaped('apotheosis:reforging_table', ['WIA', 'SRS', 'NNN'], {
      W: 'sincrown:warden_ingot', I: 'minecraft:netherite_ingot', A: 'sincrown:ashen_ingot',
      R: 'apotheosis:simple_reforging_table', S: 'apotheosis:arcane_sands', N: 'minecraft:nether_bricks'
    }).id('sincrown_pack:crowned_reforge')
  }
  if (Platform.isLoaded('create')) {
    e.remove({ id: 'create:crafting/kinetics/rotation_speed_controller' })
    e.shaped('create:rotation_speed_controller', [' M ', 'GCG'], {
      M: 'create:precision_mechanism', G: 'sincrown:greed_coin', C: 'create:brass_casing'
    }).id('sincrown_pack:sealed_governor')
    // Create 6.0.10: stop renewable nuggets being repacked into valuable ingots.
    // No blanket ban on ore processing. Review any add-on diamond conversions separately.
    const wash = (input, output, count, chance) => {
      const id = 'create:splashing/' + input
      e.remove({ id: id })
      e.custom({ type: 'create:splashing', ingredients: [{ item: 'minecraft:' + input }],
        results: [{ id: 'minecraft:' + output, count: count, chance: chance }]
      }).id('sincrown_pack:wash_' + input)
    }
    wash('gravel', 'flint', 1, 0.25)
    wash('red_sand', 'dead_bush', 1, 0.05)
    wash('soul_sand', 'quartz', 4, 0.125)
  }
})
