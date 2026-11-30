"""Shared Stream Deck configuration and key mappings."""

KEY_TOTALS = {'6': 6, '15': 15, '32': 32}


def legacy_clear_keys(next_positions):
    return {model: index + 1 for model, index in next_positions.items()}


def valid_control_keys(setup_positions, next_positions, clear_positions):
    positions = (setup_positions, next_positions, clear_positions)
    for mapping in positions:
        if not isinstance(mapping, dict) or any(
            model not in KEY_TOTALS or type(index) is not int
            for model, index in mapping.items()
        ):
            return False
    for model, total in KEY_TOTALS.items():
        keys = [mapping.get(model, total - 3 + offset)
                for offset, mapping in enumerate(positions)]
        if len(set(keys)) != 3 or any(not 0 <= key < total for key in keys):
            return False
    return True


def valid_colour_layouts(layouts, button_count, setup_positions, next_positions, clear_positions):
    if not isinstance(layouts, dict):
        return False
    for model, slots in layouts.items():
        total = KEY_TOTALS.get(model)
        if total is None or not isinstance(slots, list) or len(slots) != total:
            return False
        reserved = {setup_positions.get(model, total - 3), next_positions.get(model, total - 2),
                    clear_positions.get(model, total - 1)}
        seen = set()
        for key, index in enumerate(slots):
            if index is None:
                continue
            if (key in reserved or type(index) is not int or not 0 <= index < button_count
                    or index in seen):
                return False
            seen.add(index)
    return True


def cue_keys(key_count, positions, buttons, count, next_positions=None, clear_positions=None,
             colour_layouts=None):
    """Build the physical page. Colour indices skip the three control keys."""
    keys = [('empty', '', '#10162c')] * key_count
    model = str(key_count)
    back = positions.get(model, key_count - 3)
    next_key = (next_positions or {}).get(model, key_count - 2)
    clear_key = next_key + 1 if clear_positions is None else clear_positions.get(model, key_count - 1)
    reserved = {back, next_key, clear_key}
    slots = (colour_layouts or {}).get(model)
    if slots is None:
        colour_keys = (key for key in range(key_count) if key not in reserved)
        placement = ((key, index) for index, (key, _) in enumerate(zip(colour_keys, buttons)))
    else:
        placement = ((key, index) for key, index in enumerate(slots)
                     if key not in reserved and index is not None and 0 <= index < len(buttons))
    for key, index in placement:
        button = buttons[index]
        keys[key] = (index, button['name'], button['color'])
    keys[back] = ('setup', 'Setup', '#000000')
    keys[next_key] = ('next', f'NEXT\n{count}', '#000000')
    keys[clear_key] = ('clear', 'CLEAR', '#000000')
    return keys


def setup_page(key_count, columns, address, hold=None, error=None):
    keys = [('empty', '', '#10162c')] * key_count
    keys[0] = ('logo', 'NEP', '#151b3b')
    keys[1] = ('ip', address, '#000000')
    keys[columns - 1] = ('quit', 'Quit\nChromium', '#000000')
    keys[key_count - columns] = ('cue', 'Cue', '#000000')
    keys[-2] = ('reboot', 'Restart', '#000000')
    keys[-1] = ('poweroff', 'Shutdown', '#000000')
    if hold is not None:
        action, seconds = hold
        key = (key_count - 2 if action == 'reboot' else key_count - 1) - columns
        keys[key] = ('timer', str(seconds), '#000000')
    if error is not None:
        key = (key_count - 2 if error == 'reboot' else key_count - 1) - columns
        keys[key] = ('error', 'Power\nfailed', '#000000')
    return keys
