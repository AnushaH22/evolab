from src.ui import Button


def test_button_contains_points_inside():
    button = Button("pause", 100, 50, 80, 30)
    assert button.contains((100, 50))
    assert button.contains((150, 70))


def test_button_ignores_points_outside():
    button = Button("pause", 100, 50, 80, 30)
    assert not button.contains((99, 60))
    assert not button.contains((180, 60))
    assert not button.contains((120, 80))
    
    