"""Shared Stream Deck configuration and key mappings."""

SETUP_MODELS = {str(count): count for count in (6, 15, 32)}


def valid_setup_keys(positions):
    return isinstance(positions, dict) and all(
        model in SETUP_MODELS and type(index) is int
        and 0 <= index < SETUP_MODELS[model] - 2
        for model, index in positions.items()
    )


def setup_key(key_count, positions):
    return positions.get(str(key_count), key_count - 3)


def cue_keys(key_count, positions, buttons, count):
    """Build the physical page. Colour indices skip the Setup key."""
    keys = [('empty', '', '#10162c')] * key_count
    back = setup_key(key_count, positions)
    colour_keys = (key for key in range(key_count - 2) if key != back)
    for index, (key, button) in enumerate(zip(colour_keys, buttons)):
        keys[key] = (index, button['name'], button['color'])
    keys[back] = ('setup', 'Setup', '#204c87')
    keys[-2] = ('next', f'NEXT\n{count}', '#333333')
    keys[-1] = ('clear', 'CLEAR', '#555555')
    return keys


def setup_page(key_count, columns, address, hold=None, error=None):
    keys = [('empty', '', '#10162c')] * key_count
    keys[0] = ('logo', 'NEP', '#151b3b')
    keys[1] = ('ip', address, '#1d2d58')
    keys[key_count - columns] = ('cue', 'Cue', '#204c87')
    keys[-2] = ('reboot', 'Restart', '#72451f')
    keys[-1] = ('poweroff', 'Shutdown', '#6d2635')
    if hold is not None:
        action, seconds = hold
        key = (key_count - 2 if action == 'reboot' else key_count - 1) - columns
        keys[key] = ('timer', str(seconds), '#704f26')
    if error is not None:
        key = (key_count - 2 if error == 'reboot' else key_count - 1) - columns
        keys[key] = ('error', 'Power\nfailed', '#6d2635')
    return keys
