"""Rebuild the locked 1.21.1 pack's key audit, options and first-load fallback."""
import io
import json
import re
import subprocess
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from fetch_mods import MODS, OVR, ROOT

REPORT = ROOT / 'manifests/keybindings.tsv'
OPTIONS = OVR / 'options.txt'
FALLBACK = OVR / 'kubejs/config/sincrown_keys.json'
UNKNOWN = 'key.keyboard.unknown'

# InputConstants.Type (1.21.1). Codes not in the audited subset fail closed.
GLFW = {
    -1: 'unknown', 32: 'space', 39: 'apostrophe', 44: 'comma', 45: 'minus',
    46: 'period', 47: 'slash', 59: 'semicolon', 61: 'equal', 91: 'left.bracket',
    92: 'backslash', 93: 'right.bracket', 96: 'grave.accent', 256: 'escape',
    257: 'enter', 258: 'tab', 259: 'backspace', 260: 'insert', 261: 'delete',
    262: 'right', 263: 'left', 264: 'down', 265: 'up', 266: 'page.up',
    267: 'page.down', 268: 'home', 269: 'end', 334: 'keypad.add',
    340: 'left.shift', 341: 'left.control', 342: 'left.alt',
    344: 'right.shift', 345: 'right.control', 346: 'right.alt',
    **{i: chr(i).lower() for i in [*range(48, 58), *range(65, 91)]},
    **{290+i: f'f{i+1}' for i in range(25)},
    **{320+i: f'keypad.{i}' for i in range(10)},
}

# Vanilla names and contexts from Options.<init> and setForgeKeybindProperties.
VANILLA = {
    'IN_GAME': 'forward:w left:a back:s right:d jump:space sneak:left.shift sprint:left.control '
               'attack:mouse.left chat:t playerlist:tab command:slash togglePerspective:f5 smoothCamera:unknown',
    'UNIVERSAL': 'use:mouse.right drop:q inventory:e pickItem:mouse.middle socialInteractions:p '
                 'screenshot:f2 fullscreen:f11 spectatorOutlines:unknown swapOffhand:f saveToolbarActivator:c '
                 'loadToolbarActivator:x advancements:l ' + ' '.join(f'hotbar.{i}:{i}' for i in range(1, 10))
}

PRESET = {
    'key.command': 'semicolon', 'key.saveToolbarActivator': 'unknown', 'key.loadToolbarActivator': 'unknown',
    'key.sincrown.slot_1': 'r', 'key.sincrown.slot_2': 'v', 'key.sincrown.slot_3': 'z',
    'key.sincrown.slot_4': 'b', 'key.sincrown.tree': 'k', 'key.sincrown.greed_vault': 'h',
    'key.sincrown.guidance': 'j', 'key.sincrown.live_stats': 'o',
    'key.irons_spellbooks.spellbook_cast': 'c', 'key.irons_spellbooks.spell_wheel': 'left.alt',
    'key.irons_spellbooks.spell_bar_modifier': 'unknown',
    'keybinds.bettercombat.feint': 'x', 'key.curios.open.desc': 'g',
    'key.sophisticatedbackpacks.open_backpack': 'n',
    'key.sophisticatedbackpacks.inventory_interaction': 'unknown',
    'key.sophisticatedbackpacks.toggle_upgrade_1': 'unknown',
    'key.sophisticatedbackpacks.toggle_upgrade_2': 'unknown',
    'key.simplyswords.mainhand_ability': 'y', 'key.simplyswords.offhand_ability': 'u',
    'key.cataclysm.ability': 'backslash', 'key.cataclysm.helmet_ability': 'left.bracket',
    'key.cataclysm.chestplate_ability': 'right.bracket', 'key.cataclysm.boots_ability': 'apostrophe',
    'gui.xaero_open_map': 'm', 'gui.xaero_new_waypoint': 'comma',
    'gui.xaero_waypoints_key': 'period', 'gui.xaero_enlarge_map': 'slash',
    'gui.xaero_open_settings': 'unknown', 'gui.xaero_minimap_settings': 'unknown',
    'key.ftbquests.quests': 'f6', 'key.ftbteams.open_gui': 'f7', 'key.corpse.death_history': 'f8',
    'key.apotheosis.open_world_tier_select': 'f9', 'key.apotheosis.toggle_radial_mining': 'unknown',
    'key.apotheosis.toggle_attribute_bonuses': 'unknown',
    'key.kubejs.kubedex': 'unknown', 'key.simplytooltips.capture_gif': 'unknown',
    'key.simplytooltips.cycle_tab': 'unknown', 'key.twilightforest.zoom': 'unknown',
    'key.twilightforest.swap_hotbar': 'unknown', 'key.twilightforest.item_display_map_cycle': 'unknown',
    'key.sophisticatedcore.transfer_to_storage': 'unknown',
    'key.sophisticatedcore.transfer_to_inventory': 'unknown',
    'key.refinedstorage.focus_search_bar': 'unknown',
    'key.refinedstorage.clear_crafting_grid_matrix_to_inventory': 'unknown',
    'key.refinedstorage.open_wireless_grid': 'unknown',
    'key.refinedstorage.open_portable_grid': 'unknown',
    'key.refinedstorage.open_wireless_autocrafting_monitor': 'unknown',
    'key.ponder.ponder': 'i', 'create.keyinfo.toolmenu': 'minus', 'create.keyinfo.toolbelt': 'equal',
    'create.keyinfo.shift_modifier': 'home', 'create.keyinfo.ctrl_modifier': 'right.control',
    'create.keyinfo.alt_modifier': 'right.alt', 'key.jade.show_details': 'grave.accent',
}

def code(name):
    return ('key.' if name.startswith('mouse.') else 'key.keyboard.') + name

def scan():
    """Scan every class, including JiJs. Disassemble registration sites, not just lang keys."""
    counts = Counter()
    refs = defaultdict(list)
    registrars = """
    AdventureKeys ModKeyMappings Keybindings Main AllKeys PonderKeybinds KeyRegistry
    KeybindHolder FTBQuestsKeyMappings FTBTeamsClient KeyMappings JadeClient ClientProxy
    InternalKeyMappings KubeJSClientEventHandler ModKeybind ModernFixClientForge
    TrailsManager WingsManager AbilityKeybindHandler TooltipKeybinds SinCrownClient
    KeybindHandler ClientEventHandler TFKeyBinds MinimapKeyMappings XMinimapKeyMappings ControlsRegister
    RSClientModInitializer
    """.split()
    classes = {}

    def visit(archive, jar):
        for name in archive.namelist():
            if name.endswith('.jar'):
                with zipfile.ZipFile(io.BytesIO(archive.read(name))) as inner:
                    visit(inner, jar)
            if not name.endswith('.class'):
                continue
            counts[jar] += 1
            data = archive.read(name)
            if b'KeyMapping' not in data and b'KeyConflictContext' not in data:
                continue
            cls = name[:-6].replace('/', '.')
            refs[jar].append(cls)
            short = cls.split('.')[-1]
            if short == 'KeyMappings' and not cls.startswith('io.redspace.ironsspellbooks.'):
                continue
            if cls == 'com.refinedmods.refinedstorage.neoforge.ClientModInitializer':
                short = 'RSClientModInitializer'
            if short not in registrars:
                continue
            if short == 'ClientEventHandler' and 'sophisticatedcore' not in cls:
                continue
            if short == 'ControlsRegister' and not cls.startswith('xaero.map.'):
                continue
            if short in classes:
                raise ValueError('ambiguous key factory: ' + cls)
            classes[short] = (jar, cls, data)

    for file in sorted(MODS.glob('*.jar')):
        counts[file.name] = 0
        with zipfile.ZipFile(file) as archive:
            visit(archive, file.name)
    if set(registrars) != classes.keys():
        raise ValueError(('missing registration sites', set(registrars)-classes.keys()))
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for short, (_, _, data) in classes.items():
            path = Path(tmp)/(short+'.class')
            path.write_bytes(data)
            paths.append(str(path))
        text = subprocess.check_output(['javap', '-p', '-c', *paths], encoding='utf8', errors='replace')
    bodies = {}
    by_cls = {cls: key for key, (_, cls, _) in classes.items()}
    for block in text.split('Compiled from ')[1:]:
        cls = re.search(r'\bclass ([\w.$]+)', block)[1]
        bodies[by_cls[cls]] = block
    return counts, refs, classes, bodies

def mappings(bodies):
    """Decode constructor arguments and the pack's enum, loop and builder factories."""
    rows = {}

    def add(site, name, key, context='UNIVERSAL', modifier='NONE'):
        if name in rows:
            raise ValueError('duplicate mapping: '+name)
        value = code(GLFW[key] if isinstance(key, int) else key)
        if modifier != 'NONE':
            value += ':'+modifier.replace('CONTROL_OR_COMMAND', 'CONTROL')
        rows[name] = (site, context, value)

    for context, items in VANILLA.items():
        for pair in items.split():
            name, key = pair.split(':')
            add('Options', 'key.'+name, key, context)

    def number(block):
        match = re.search(r'(?:bipush|sipush)\s+(\d+)|iconst_(m1|\d)|InputConstants\.(UNKNOWN)', block)
        if not match:
            raise ValueError(block[:250])
        return int(match[1] or (match[2] if match[2] and match[2]!='m1' else -1))

    def field(block, kind, default):
        match = re.search(kind+r'\.(\w+):', block)
        return match[1] if match else default

    for site, body in bodies.items():
        if site in ('SinCrownClient', 'TFKeyBinds', 'AllKeys', 'PonderKeybinds', 'JadeClient', 'ClientProxy'):
            prefix, names = {
                'SinCrownClient': ('key.sincrown.', 'live_stats guidance tree greed_vault slot_1 slot_2 slot_3 slot_4'),
                'TFKeyBinds': ('key.twilightforest.', 'red_thread_vision item_display_map_cycle zoom swap_hotbar'),
                'AllKeys': ('create.keyinfo.', 'toolmenu toolbelt rotate_menu shift_modifier ctrl_modifier alt_modifier'),
                'PonderKeybinds': ('key.ponder.', 'ponder'),
                'JadeClient': ('key.jade.', 'config show_overlay toggle_liquid show_recipes show_uses narrate'),
                'ClientProxy': ('key.jade.', 'show_details'),
            }[site]
            for name in names.split():
                tail = body.split('// String '+name+'\n')[-1]
                if tail == body:
                    raise ValueError((site, name))
                add(site, prefix+name, number(tail[:300]), 'IN_GAME' if prefix=='key.jade.' else 'UNIVERSAL')
        elif site == 'ModKeyMappings':
            for item in re.findall(r'ModItems\.(\w+):', body):
                action = 'activate' if item=='HELIUM_FLAMINGO' else 'toggle'
                add(site, 'artifacts.key.'+item.lower()+'.'+action, -1)
        elif site == 'KeyMappings':
            for name in ['spell_wheel','spell_wheel_toggle','spellbook_cast','spell_bar_modifier']:
                block = body.split('// String '+name+'\n')[1].split('invokespecial')[0]
                add(site, 'key.irons_spellbooks.'+name, number(block), field(block,'KeyConflictContext',None))
            loop = body.split('// String spell_quick_cast_%d')[0]
            count = int(re.findall(r'bipush\s+(\d+)', loop)[-1])
            for i in range(1, count+1):
                add(site, f'key.irons_spellbooks.spell_quick_cast_{i}', -1, 'IN_GAME')
        elif site == 'KeybindHolder':
            # toggleBoxes is constructed but registerKeybinds only submits keybind.
            name = re.search(r'String (key\.entityculling\.\w+)\n', body)[1]
            add(site, name, number(body.split('String '+name+'\n')[1]))
        elif site == 'FTBQuestsKeyMappings':
            body = body.split('static {};')[-1]
            for name in ('quests', 'cycle_pinned_tracker'):
                block = body.split('String '+name+'\n')[1].split('Input.createKeyMapping')[0]
                add(site, 'key.ftbquests.'+name, -1, field(block,'KeyConflict',None))
            category = None
            for name, block in re.findall(r'// String (\w+)\n(.*?)(?=// String |\Z)',body,re.S):
                if name in ('gui','gui_editor','gui_quest_panel'):
                    category = name
                elif category and name != 'add_item' and 'putstatic' in block:
                    # KEY_GUI_ADD_ITEM is constructed but omitted from QUEST_PANEL_KEYS.
                    add(site, f'key.ftbquests.{category}.{name}', number(block), 'GUI', field(block,'KeyModifier','NONE'))
        elif site == 'InternalKeyMappings':
            for name, block in re.findall(r'// String (key\.jei\.\S+)\n(.*?)IJeiKeyMappingInternal.register:', body, re.S):
                build = re.search(r'Builder\.build(\w+):', block)[1]
                key = number(block) if build=='KeyboardKey' else {
                    'Unbound': -1, 'MouseLeft':'mouse.left', 'MouseRight':'mouse.right', 'MouseMiddle':'mouse.middle'
                }[build]
                add(site, name, key, field(block,'JeiKeyConflictContext',None), field(block,'JeiKeyModifier','NONE'))
        elif site == 'RSClientModInitializer':
            body = body.split('onRegisterKeyMappings(')[-1].split('private static ')[0]
            for code_text, _ in re.findall(r'\bnew\s+#\d+\s+// class net/minecraft/client/KeyMapping\n(.*?)KeyMapping\."<init>":\(([^)]+)\)', body, re.S):
                raw = re.search(r'ContentNames\.(\w+)_TRANSLATION_KEY:', code_text)[1].lower().replace('clear_crafting_matrix_', 'clear_crafting_grid_matrix_')
                name = 'key.refinedstorage.' + raw
                ctx = field(code_text, 'KeyConflictContext', 'UNIVERSAL')
                mod = field(code_text, 'KeyModifier', 'NONE')
                key = -1 if 'InputConstants.UNKNOWN' in code_text else number(code_text)
                add(site, name, key, ctx, mod)
        else:
            # Xaero World Map registers two fallback actions only if Minimap is absent.
            if site == 'ControlsRegister':
                body = body.split('static {};')[-1]
            for block in re.findall(r'\bnew\s+#\d+\s+// class net/minecraft/client/KeyMapping\n(.*?)KeyMapping\."<init>"',body,re.S):
                strings = re.findall(r'// String (\S+)', block)
                context = field(block, 'KeyConflictContext', 'UNIVERSAL')
                key = number(block)
                if site == 'AdventureKeys':
                    name = 'key.apotheosis.'+(strings[1] if strings[0]=='key' else 'toggle_attribute_bonuses')
                elif site == 'ClientEventHandler':
                    name = 'key.sophisticatedcore.'+strings[0]
                    context = re.search(r'\$(\w+KeyConflictContext)\.INSTANCE',block)[1]
                    if 'Type.MOUSE' in block:
                        key = 'mouse.middle'
                elif site == 'KeybindHandler':
                    name = 'key.sophisticatedbackpacks.'+strings[0]
                    if 'BackpackKeyConflictContext.INSTANCE' in block:
                        context = 'BackpackKeyConflictContext'
                else:
                    name = strings[0]
                add(site, name, key, context, field(block,'KeyModifier','NONE'))
    if PRESET.keys()-rows.keys():
        raise ValueError(('not registered', PRESET.keys()-rows.keys()))
    return rows

def audit(write=False):
    counts, refs, classes, bodies = scan()
    rows = mappings(bodies)
    preset = {name: code(key) for name, key in PRESET.items()}
    options = ''.join(f'key_{n}:{v}\n' for n,v in preset.items()) if write else OPTIONS.read_text('utf8')
    actual = {}
    legal = {code(k) for k in GLFW.values()}
    for line in options.splitlines():
        name, _, value = line.partition(':')
        if not name.startswith('key_') or name[4:] not in rows or name[4:] in actual or value not in legal:
            raise ValueError('invalid or duplicate option: '+line)
        actual[name[4:]] = value
    if actual != preset or (not write and json.loads(FALLBACK.read_text('utf8')) != actual):
        raise ValueError('preset drift; run scripts/audit_keys.py')
    world = defaultdict(list)
    groups = defaultdict(list)
    for name, (site, context, default) in rows.items():
        jar, cls, _ = ('Minecraft 1.21.1','net.minecraft.client.Options',None) if site=='Options' else classes[site]
        value = actual.get(name, default)
        groups[jar].append((cls, name, context, default, value))
        if not context:
            raise ValueError(('missing context', name))
        if context in ('IN_GAME', 'UNIVERSAL', 'BackpackKeyConflictContext') and value != UNKNOWN:
            world[value.split(':')[0]].append(name)
    conflicts = {k:v for k,v in world.items() if len(v)>1}
    if conflicts:
        raise ValueError(('world binding collision', conflicts))
    report = ['jar\tclasses\tkey_ref_classes\tfactory\tname\tcontext\tdefault\tpreset']
    for jar in ['Minecraft 1.21.1', *counts]:
        for entry in sorted(groups[jar]) or [('-',)*5]:
            report.append('\t'.join([jar, str(counts.get(jar,'-')), str(len(refs[jar])), *entry]))
    text = '\n'.join(report)+'\n'
    if write:
        OPTIONS.write_text(options, 'utf8', newline='\n')
        FALLBACK.parent.mkdir(parents=True, exist_ok=True)
        FALLBACK.write_text(json.dumps(preset, indent=2)+'\n', 'utf8', newline='\n')
        REPORT.write_text(text, 'utf8', newline='\n')
    elif REPORT.read_text('utf8') != text:
        raise ValueError('key registration audit changed')
    vanilla = len(groups['Minecraft 1.21.1'])
    print(f'PASS keys: {len(counts)} JARs, {sum(counts.values())} classes incl. nested, '
          f'{len(rows)-vanilla} mod + {vanilla} vanilla mappings; {len(actual)} options, '
          f'{len(world)} bound world keys, 0 IN_GAME/UNIVERSAL conflicts')

if __name__ == '__main__':
    audit(write=True)
