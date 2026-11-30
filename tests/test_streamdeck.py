import os
import unittest
from unittest.mock import Mock, patch

from PIL import Image, ImageFont

from deck_layout import cue_keys, setup_page
from streamdeck_worker import DeckPage, paint_key, queue_command, request_power


class StreamDeckPageTest(unittest.TestCase):
    def setUp(self):
        self.controller = DeckPage()
        self.controller.keys = setup_page(6, 3, 'IP\n192.168.\n0.42')

    def test_startup_layout_and_navigation(self):
        self.assertEqual(self.controller.page, 'setup')
        self.assertEqual([key[0] for key in self.controller.keys],
                         ['logo', 'ip', 'quit', 'cue', 'reboot', 'poweroff'])
        self.assertIsNone(self.controller.key_change(3, True, 0))
        self.assertEqual(self.controller.page, 'cue')
        buttons = [{'name': 'RED', 'color': '#ff0000'}, {'name': 'BLUE', 'color': '#0000ff'}]
        self.controller.keys = cue_keys(6, {'6': 1}, buttons, 12)
        self.assertEqual([key[0] for key in self.controller.keys],
                         [0, 'setup', 1, 'empty', 'next', 'clear'])
        self.assertEqual(self.controller.keys[-2][1], 'NEXT\n12')
        self.assertEqual(queue_command(self.controller.key_change(2, True, 0)),
                         {'action': 'add', 'index': 1})
        self.assertIsNone(self.controller.key_change(1, True, 0))
        self.assertEqual(self.controller.page, 'setup')

    def test_move_next_and_clear_as_an_adjacent_pair(self):
        buttons = [{'name': 'RED', 'color': '#ff0000'}, {'name': 'BLUE', 'color': '#0000ff'}]
        keys = cue_keys(6, {'6': 4}, buttons, 7, {'6': 0})
        self.assertEqual([key[0] for key in keys], ['next', 'clear', 0, 1, 'setup', 'empty'])
        self.assertEqual(keys[0][1], 'NEXT\n7')
        self.assertTrue(all(keys[index][2] == '#000000' for index in (0, 1, 4)))

    def test_next_and_clear_can_use_separate_rows(self):
        buttons = [{'name': 'RED', 'color': '#ff0000'}, {'name': 'BLUE', 'color': '#0000ff'}]
        keys = cue_keys(6, {'6': 4}, buttons, 7, {'6': 2}, {'6': 0})
        self.assertEqual([key[0] for key in keys], ['clear', 0, 'next', 1, 'setup', 'empty'])
        self.assertEqual(keys[2][1], 'NEXT\n7')

    def test_control_key_images_include_distinct_icons_and_text(self):
        deck = Mock()
        helpers = Mock()
        helpers.create_image.side_effect = lambda _, background: Image.new('RGB', (72, 72), background)
        helpers.to_native_format.side_effect = lambda _, image: image
        with patch('streamdeck_worker.key_font', return_value=ImageFont.load_default()):
            paint_key(deck, 0, ('next', 'NEXT\n12', '#000000'), helpers, None)
            paint_key(deck, 1, ('clear', 'CLEAR', '#000000'), helpers, None)
        next_key, clear_key = [call.args[1] for call in deck.set_key_image.call_args_list]
        for key in (next_key, clear_key):
            self.assertIsNotNone(key.crop((0, 0, 72, 24)).getbbox())
            self.assertIsNotNone(key.crop((0, 28, 72, 72)).getbbox())
        self.assertNotEqual(next_key.crop((0, 0, 72, 24)).tobytes(),
                            clear_key.crop((0, 0, 72, 24)).tobytes())

    def test_quit_chromium_is_available_in_setup_and_cannot_interrupt_a_power_hold(self):
        for total, columns in ((6, 3), (15, 5), (32, 8)):
            self.assertEqual(setup_page(total, columns, 'IP')[columns - 1][0], 'quit')
        self.assertEqual(self.controller.key_change(2, True, 0), 'quit')
        self.controller.key_change(5, True, 1)
        self.assertIsNone(self.controller.key_change(2, True, 2))
        self.controller.key_change(5, False, 2)
        self.assertEqual(self.controller.key_change(2, True, 3), 'quit')
        self.controller.key_change(3, True, 4)
        self.assertEqual(self.controller.page, 'cue')
        self.assertIsNone(self.controller.key_change(2, True, 5))

    def test_sparse_colour_layout_keeps_empty_keys_and_queue_indices(self):
        buttons = [{'name': 'BLUE', 'color': '#1565c0'}, {'name': 'GOLD', 'color': '#ffd700'}]
        slots = [None] * 15
        slots[11], slots[4] = 0, 1
        keys = cue_keys(15, {}, buttons, 0, colour_layouts={'15': slots})
        self.assertEqual(keys[0][0], 'empty')
        self.assertEqual(keys[4][:2], (1, 'GOLD'))
        self.assertEqual(keys[11][:2], (0, 'BLUE'))
        self.assertEqual(queue_command(keys[11][0]), {'action': 'add', 'index': 0})
        self.assertEqual(keys[12][0], 'setup')

    def test_short_press_cancels_and_hold_fires_once(self):
        self.controller.key_change(4, True, 10)
        self.assertEqual(self.controller.countdown(10), ('reboot', 3))
        self.assertEqual(self.controller.countdown(11), ('reboot', 2))
        self.assertEqual(self.controller.countdown(12), ('reboot', 1))
        self.assertIsNone(self.controller.take_power_action(12.99))
        self.controller.key_change(4, False, 12.99)
        self.assertIsNone(self.controller.countdown(13))
        self.assertIsNone(self.controller.take_power_action(13))
        self.controller.key_change(5, True, 20)
        self.assertEqual(self.controller.countdown(23), ('poweroff', 0))
        self.assertEqual(self.controller.take_power_action(23), 'poweroff')
        self.assertIsNone(self.controller.take_power_action(24))

    def test_countdown_above_power_button_on_each_layout(self):
        for count, columns in [(6, 3), (15, 5), (32, 8)]:
            for offset, action in [(2, 'reboot'), (1, 'poweroff')]:
                keys = setup_page(count, columns, 'IP', (action, 2))
                self.assertEqual(keys[0][0], 'logo')
                self.assertEqual(keys[-offset][0], action)
                self.assertEqual(keys[count - offset - columns][:2], ('timer', '2'))

    def test_only_installed_worker_can_request_power(self):
        with patch('streamdeck_worker.subprocess.run') as command:
            with patch.dict(os.environ, {'EVS_ENABLE_POWER': '0'}):
                self.assertFalse(request_power('reboot'))
                command.assert_not_called()
            with patch.dict(os.environ, {'EVS_ENABLE_POWER': '1'}):
                self.assertFalse(request_power('halt'))
                command.assert_not_called()
                for action in ('reboot', 'poweroff'):
                    self.assertTrue(request_power(action))
                    command.assert_called_with(
                        ['/usr/bin/sudo', '-n', '/usr/bin/systemctl', action],
                        check=True, timeout=5,
                    )
