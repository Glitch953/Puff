import random

from world import BIRD_R, BIRD_X, GROUND, World


def make_world():
    return World(random.Random(1))


def test_waits_for_first_flap():
    w = make_world()
    y = w.y
    w.step()
    assert w.y == y and not w.rocks


def test_flap_goes_up_then_gravity_wins():
    w = make_world()
    start = w.y
    w.flap()
    w.step()
    assert w.y < start
    for _ in range(40):
        w.step()
    assert w.y > start


def test_ground_kills_and_dead_bird_cant_flap():
    w = make_world()
    w.flap()
    for _ in range(200):
        w.step()
    assert w.dead and w.y == GROUND - BIRD_R
    w.flap()
    w.step()
    assert w.y == GROUND - BIRD_R


def test_score_counts_once():
    w = make_world()
    w.flap()
    w.add_rock(BIRD_X - 70)
    w.rocks[0].top, w.rocks[0].bottom = 0, GROUND
    w.step()
    w.step()
    assert w.score == 1


def test_collision():
    w = make_world()
    w.add_rock(BIRD_X)
    rock = w.rocks[0]
    middle = (rock.top + rock.bottom) / 2
    assert not rock.hits(BIRD_X, middle, BIRD_R)
    assert rock.hits(BIRD_X, rock.top, BIRD_R)
    assert rock.hits(BIRD_X, rock.bottom, BIRD_R)


def test_reset():
    w = make_world()
    w.flap()
    for _ in range(200):
        w.step()
    w.reset()
    assert not w.dead and w.score == 0 and not w.rocks
