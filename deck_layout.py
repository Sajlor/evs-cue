"""Shared Stream Deck configuration and key mappings."""

COLUMNS_BY_MODEL = {'6': 3, '15': 5, '32': 8}


def valid_control_keys(setup_positions, next_positions):
    for positions in (setup_positions, next_positions):
        if not isinstance(positions, dict) or any(
            model not in COLUMNS_BY_MODEL or type(index) is not int
            for model, index in positions.items()
        ):
            return False
    for model, columns in COLUMNS_BY_MODEL.items():
        total = int(model)
        setup = setup_positions.get(model, total - 3)
        next_key = next_positions.get(model, total - 2)
        if (not 0 <= setup < total or not 0 <= next_key < total - 1
                or next_key % columns == columns - 1 or setup in (next_key, next_key + 1)):
            return False
    return True


def cue_keys(key_count, positions, buttons, count, next_positions=None):
    """Build the physical page. Colour indices skip the three control keys."""
    keys = [('empty', '', '#10162c')] * key_count
    model = str(key_count)
    back = positions.get(model, key_count - 3)
    next_key = (next_positions or {}).get(model, key_count - 2)
    reserved = {back, next_key, next_key + 1}
    colour_keys = (key for key in range(key_count) if key not in reserved)
    for index, (key, button) in enumerate(zip(colour_keys, buttons)):
        keys[key] = (index, button['name'], button['color'])
    keys[back] = ('setup', 'Setup', '#000000')
    keys[next_key] = ('next', f'NEXT\n{count}', '#000000')
    keys[next_key + 1] = ('clear', 'CLEAR', '#000000')
    return keys


def setup_page(key_count, columns, address, hold=None, error=None):
    keys = [('empty', '', '#10162c')] * key_count
    keys[0] = ('logo', 'NEP', '#151b3b')
    keys[1] = ('ip', address, '#000000')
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
