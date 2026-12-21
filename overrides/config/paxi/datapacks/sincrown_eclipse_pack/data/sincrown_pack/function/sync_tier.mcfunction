execute store result score #tier sc_world run sincrown tier get
execute if score #tier sc_world matches 2.. run tag @a[tag=!pack_tier_2] add pack_tier_2
execute if score #tier sc_world matches ..1 run tag @a[tag=pack_tier_2] remove pack_tier_2
execute if score #tier sc_world matches 3.. run tag @a[tag=!pack_tier_3] add pack_tier_3
execute if score #tier sc_world matches ..2 run tag @a[tag=pack_tier_3] remove pack_tier_3
execute if score #tier sc_world matches 4.. run tag @a[tag=!pack_tier_4] add pack_tier_4
execute if score #tier sc_world matches ..3 run tag @a[tag=pack_tier_4] remove pack_tier_4
execute if score #tier sc_world matches 2.. run advancement grant @a[advancements={sincrown_pack:tier_2=false}] only sincrown_pack:tier_2
execute if score #tier sc_world matches 4.. run advancement grant @a[advancements={sincrown_pack:cataclysm_open=false}] only sincrown_pack:cataclysm_open
advancement grant @a[advancements={sincrown:three_crowns=true,sincrown_pack:cataclysm_open=false}] only sincrown_pack:cataclysm_open
