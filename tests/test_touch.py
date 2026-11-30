"""Touch-screen helpers: tap-to-walk paths, the D-pad and the on-screen letter keyboard."""
import touch

GRID = ["#######",
        "#..D..#",
        "#.###.#",
        "#.....#",
        "#######"]


def open_(x, y):
    return 0 <= y < len(GRID) and 0 <= x < len(GRID[0]) and GRID[y][x] != "#"


def through(x, y):
    return open_(x, y) and GRID[y][x] != "D"


def test_path_is_the_shortest_route_of_single_steps():
    path = touch.walk_path((1, 1), (5, 3), open_, through)
    assert len(path) == 6 and path[-1] == (5, 3)
    steps = [(1, 1)] + path
    assert all(abs(ax - bx) + abs(ay - by) == 1 for (ax, ay), (bx, by) in zip(steps, steps[1:]))


def test_path_goes_around_a_dig_site_instead_of_through_it():
    path = touch.walk_path((1, 1), (5, 1), open_, through)
    assert (3, 1) not in path
    assert path[-1] == (5, 1)


def test_a_dig_site_can_be_the_destination():
    assert touch.walk_path((1, 1), (3, 1), open_, through) == [(2, 1), (3, 1)]


def test_no_path_to_a_wall_or_to_where_you_stand():
    assert touch.walk_path((1, 1), (2, 2), open_, through) == []
    assert touch.walk_path((1, 1), (1, 1), open_, through) == []


def test_dpad_tells_which_way_each_arrow_points():
    for rect, (dx, dy) in touch.dpad():
        assert touch.dpad_dir(rect.center) == (dx, dy)
    assert {d for _, d in touch.dpad()} == {(0, -1), (0, 1), (-1, 0), (1, 0)}
    assert touch.dpad_dir((640, 100)) is None


def test_dpad_fits_on_screen_and_arrows_are_finger_sized():
    for rect, _ in touch.dpad():
        assert rect.left >= 0 and rect.bottom <= 720
        assert min(rect.size) >= 72


def test_keyboard_has_every_letter_once_plus_delete_space_and_ok():
    keys = [k for _, k in touch.keyboard((240, 280))]
    letters = [k for k in keys if len(k) == 1 and k.isalpha()]
    assert sorted(letters) == [chr(c) for c in range(ord("a"), ord("z") + 1)]
    assert {"del", " ", "ok"} <= set(keys)


def test_keyboard_keys_do_not_overlap():
    rects = [r for r, _ in touch.keyboard((240, 280))]
    assert not any(a.colliderect(b) for i, a in enumerate(rects) for b in rects[i + 1:])


def test_names_get_capitals_like_a_phone_keyboard():
    assert touch.auto_case("", "s") == "S"
    assert touch.auto_case("S", "a") == "a"
    assert touch.auto_case("Mary ", "j") == "J"
    assert touch.auto_case("Mary-", "k") == "K"
    assert touch.auto_case("Sam", "'") == "'"
