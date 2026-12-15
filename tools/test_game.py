"""Checks flying, shooting and drawing. Run: python tools/test_game.py [missions]"""
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "user", "games", "ProbeTheSkies", "game"))

from flight import A, B, BALLOON, BRIDGE, DRIFT, LONG, REACHED, ROUND, TWIN, DOWN, FPS, HIGH, HULL, LEFT, LIVES, POINTS, RIGHT, SCOUT, STRIP, TOUGH, UP, Balloon, Airship, Flight, Ground, Scout, Twin, pilot, turn_to
from game import Game
from view import EYE_X, EYE_Y, H, HALF, LENS, W


def alone(mission=0, **at):
    """A flight with nobody else in the air."""
    f = Flight(1, mission)
    f.coming, f.safe = [], 0
    f.wait = 10 ** 9
    for name, value in at.items():
        setattr(f.me, name, value)
    return f


def flying():
    for key, way in ((RIGHT, 1), (LEFT, -1)):
        f = alone()
        for _ in range(60):
            f.step(key)
        assert turn_to(0, f.me.heading) * way > 0.5 and f.me.roll * way > 0.5, "banking turns the plane"
        for _ in range(90):
            f.step(0)
        assert abs(f.me.roll) < 0.01, "it levels out by itself"
    f = alone()
    for _ in range(60):
        f.step(UP)
    assert f.me.y > 130 and f.me.speed < 1.6, "climbing is slower"
    for _ in range(3000):
        f.step(UP)
        assert f.me.y < HIGH + 60, f.me.y
    f = alone()
    for _ in range(90):
        f.step(A)
    assert 15 <= f.shots <= 18, f.shots
    f = alone()
    while f.state == "fly":
        f.step(DOWN)
    assert f.lives == LIVES - 1 and f.deaths == {"ground": 1}, "diving into the ground is a crash"
    f.coming = ["ahead"] * 3
    while f.state != "fly":
        f.step(0)
    assert f.hull == HULL and f.safe > 60 and len(f.coming) == 3 and f.me.y > 100, "a new plane, the same mission"
    f = alone(y=4.0, pitch=-0.1)
    f.step(0)
    for _ in range(40):
        f.step(0)
    assert f.hull == HULL - 1 and f.state == "fly" and f.me.y > 3, "a gentle touch is a bounce"
    print("flying is fine")


def fighting():
    f = alone()
    b = f.balloons[0] = Balloon(0, f.me.y, 0)
    f.balloons = [b]
    assert f.target() is None, "out of reach"
    b.z = f.me.z + 150
    while f.balloons:
        f.step(A)
        assert f.t < 60
    assert f.hits == BALLOON and f.score == POINTS["balloon"], (f.hits, f.score)
    f = alone()
    f.balloons = [Balloon(0, f.me.y, f.me.z + 60)]
    for _ in range(40):
        f.step(0)
    assert not f.balloons and f.hull == HULL - 3, "flying into a balloon hurts"
    for turning in (0, RIGHT):        # a scout behind you: sitting still is worse than turning
        lost = 0
        for seed in range(30):
            f = Flight(seed)
            f.coming, f.balloons, f.safe, f.wait = [], [], 0, 10 ** 9
            s = Scout(f.me.x, f.me.y, f.me.z - 90, 0.0, 1.6)
            s.go("hunt")
            f.scouts = [s]
            for _ in range(240):
                f.step(turning)
                if s.do == "pass":
                    break
            lost += HULL - f.hull
        if turning:
            assert lost < straight / 2, (lost, straight)
        else:
            straight = lost
            assert 30 < lost < 200, lost
    s = Scout(0, 100, 0, 0.0, 1.35)
    f = alone()
    f.scouts = [s]
    f.strike(s, SCOUT)
    for _ in range(400):
        f.step(0)
    assert f.downed == 1 and not f.scouts and f.score == POINTS["scout"]
    print("fighting is fine: a scout on your tail hits %.1f times if you fly straight, %.1f if you turn" % (straight / 30, lost / 30))


def landing():
    rnd = random.Random(4)
    for _ in range(40):                                     # home from anywhere, following the arrow
        f = alone(x=rnd.uniform(-900, 900), y=rnd.uniform(60, 300), z=rnd.uniform(-1500, 1500), heading=rnd.uniform(0, 6.28))
        f.balloons = []
        while not f.over:
            f.step(pilot(f, 18))
            assert f.t < 200 * FPS, (f.me.x, f.me.y, f.me.z)
        assert f.over == "won" and f.lives == LIVES and abs(f.me.z) < STRIP + 5, (f.over, f.lives, f.me.z)
        assert f.score == POINTS["land"] + LIVES * POINTS["life"] + f.hull * POINTS["hull"]
    print("landing is fine")


def convoy():
    f = alone(1, y=40.0, z=0.0)
    truck = Ground("truck", 0, 130, False)
    f.convoy = [truck]
    while f.convoy:
        f.step(A | DOWN if f.me.pitch > -0.28 else A)
        assert f.t < 80, "a truck can be hit in one dive"
    assert f.state == "fly" and f.score == POINTS["truck"] and f.wrecks
    f = alone(1)                                            # the engine only counts when the wagons are gone
    train = [c for c in f.convoy if c.kind != "truck"]
    assert len(train) == 5 and f.armored(train[0]) and train[0] not in f.targets()
    for c in train[1:]:
        f.strike(c, TOUGH["wagon"])
    assert not f.armored(train[0]) and f.convoy_left() == (6, 1)
    f.strike(train[0], TOUGH["engine"])
    assert f.convoy_left() == (6, 0) and not f.away and f.score == 4 * POINTS["wagon"] + POINTS["engine"]
    f = alone(1, x=-3000.0, y=150.0)                        # nobody stops the train
    f.nutz, gone = False, 0
    while not f.away:
        f.safe = 9
        f.step(0)
        assert f.t < 300 * FPS
    assert f.t > 200 * FPS and f.convoy_left() == (6, 0) and f.passed[0].z < BRIDGE + 21
    left = f.t / FPS
    while f.passed:
        f.safe = 9
        f.step(0)
    for keys, low, high in ((0, 1, 9), (RIGHT, 0, 0)):      # guns on the ground: flying straight is dangerous
        f = alone(1, x=-150.0, y=90.0, z=700.0)
        for _ in range(300):
            f.step(keys)
        assert low <= HULL - f.hull <= high, (keys, f.hull)
    f = alone(1)                                            # Nutz helps once, then reloads
    f.convoy = []
    for again in (False, True):
        s = Scout(f.me.x, f.me.y, f.me.z - 90, 0.0, 1.6)
        s.go("hunt")
        f.scouts, before = [s], f.reload
        for _ in range(60):
            f.step(0)
        assert (s.do == "hunt" or s.do == "burst") == again, (s.do, again)
        assert f.reload > 0
    print("convoy is fine: the train needs %d:%02d to the bridge" % divmod(int(left), 60))


def airship():
    f = alone(2, x=-3000.0, y=300.0)                        # nobody stops it
    f.nutz = False
    while not f.over:
        f.safe = 9
        f.step(0)
    assert f.over == "lost" and f.why == "ship" and f.lives == LIVES
    took = f.t / FPS
    assert abs(took - ((1400 ** 2 + 2200 ** 2) ** 0.5 - REACHED) / DRIFT / FPS) < 2, took
    for place, fires in (((-150, 0, 0), True), ((0, 0, -200), False), ((0, 60, 0), False), ((0, -60, 20), True)):
        f = alone(2)
        f.coming = []
        hurt = 0
        for _ in range(240):                                # it stays where it is, as seen from the airship
            f.me.x, f.me.y, f.me.z = f.ship.point(*place)
            f.me.heading = f.ship.heading
            before = f.hull
            f.step(0)
            hurt += before - f.hull
            f.hull = HULL
        assert (hurt > 0) == fires, (place, hurt)
    f = alone(2)                                            # into the gas bag: hurts and throws you out
    f.coming = []
    f.me.x, f.me.y, f.me.z = f.ship.point(0, ROUND + 1.5, 0)
    f.me.pitch = -0.4
    f.step(0)
    for _ in range(20):
        f.step(0)
    assert f.state == "fly" and f.hull == HULL - 2, f.hull
    f = alone(2)                                            # four engines, then it burns and falls
    f.coming = []
    for pod in f.ship.pods:
        f.strike(pod, 99)
    assert f.ship.state == "burn" and not f.pods() and f.score == 4 * POINTS["pod"] + POINTS["airship"]
    while f.ship:
        f.step(0)
        assert f.t < 60 * FPS
    assert len(f.wrecks) == 3 and not f.all_clear()
    while not f.scouts:
        f.step(0)
    twin = f.scouts[0]
    assert twin.kind == "twin" and twin.left == TWIN and f.twin_sent
    f.strike(twin, 4)
    f.harm(99, "test")                                      # a lost plane: he comes back with the hits he had
    while not f.scouts:
        f.step(0)
    assert f.scouts[0].kind == "twin" and f.scouts[0].left == TWIN - 4
    f.strike(f.scouts[0], 99)
    assert f.chutes and f.note == "EVIL TWIN BAILS OUT!"
    while f.scouts or f.chutes:
        f.step(0)
    assert f.all_clear()
    turns = []                                              # he turns tighter than a scout
    for kind in (Scout, Twin):
        p = kind(0, 100, 0, 0.0, 1.4)
        for _ in range(100):
            p.fly(1, 0, p.cruise)
        turns.append(p.heading)
    assert turns[1] > turns[0] * 1.2, turns
    print("airship is fine: it reaches your airfield after %d:%02d" % divmod(int(took), 60))


def missions(count):
    """Simulated players who see everything a little late."""
    for mission, lag, hold in [(m, *player) for m in (0, 1, 2) for player in ((6, 3), (8, 5), (11, 7))]:
        won, lives, times = 0, 0, []
        for seed in range(count):
            f, late, keys = Flight(seed, mission), [0] * lag, 0
            while not f.over:
                late.append(pilot(f, lag + 10))
                now = late.pop(0)
                if f.t % hold == 0:
                    keys = now
                f.step(keys)
                assert f.t < 20 * 60 * FPS, "seed %d never ends" % seed
            won += f.over == "won"
            lives += LIVES - f.lives
            times.append(f.t / FPS)
        times.sort()
        print("mission %d, reaction %d ms: %d of %d won, %.1f planes lost, %d:%02d long" % (
            mission + 1, lag * 1000 // FPS, won, count, lives / count, *divmod(int(times[count // 2]), 60)))
        assert won > count * 0.6


def drawing():
    g, rnd = Game(), random.Random(7)
    v = g.view
    for _ in range(400):                                    # the painted horizon matches the 3D ground
        me = g.flight.me
        me.heading, me.pitch, me.roll = rnd.uniform(0, 6), rnd.uniform(-0.42, 0.42), rnd.uniform(-0.72, 0.72)
        v.look(me)
        side = me.heading + rnd.uniform(-0.4, 0.4)
        x, y, z = v.seen(me.x + math.sin(side) * 1e7, me.y, me.z + math.cos(side) * 1e7)
        sx, sy = EYE_X + LENS * x / z, EYE_Y - LENS * y / z
        line = EYE_Y + LENS * math.tan(me.pitch) / math.cos(me.roll) - (sx - EYE_X) * math.tan(me.roll)
        assert abs(sy - line) < 0.1, (sy, line)
        for edge in (0, W):
            start = HALF - H + EYE_Y + LENS * math.tan(me.pitch) / math.cos(me.roll) - (edge - EYE_X) * math.tan(me.roll)
            assert 0 <= start <= HALF * 2 - H, "the strip is too short"
    held, seen = 0, set()
    for i in range(6000):
        if i % 9 == 0:
            held = rnd.choice((0, LEFT, RIGHT, UP, DOWN, A)) | rnd.choice((0, LEFT, RIGHT, UP, DOWN, A))
        pressed = rnd.choice((A, A, B, DOWN, LEFT)) if rnd.random() < 0.02 else 0
        g.update(held | pressed, pressed)
        seen.add(g.mode)
        if i % 3 == 0:
            mode = g.mode
            assert len(g.draw()) == W * H * 2, "the picture changed size"
            g.measured(mode, 0.001, 0.01, 0.01)
        g.quit = False
    assert {"title", "guide", "play", "pause", "test"} <= seen, seen
    for wide in (1, 2):                                     # the other plane from very close and from every side
        g.mode, v.wide = "play", wide
        f = g.flight = Flight(2)
        for i in range(1500):
            x, y, z = (getattr(f.me, c) + rnd.uniform(-30, 30) for c in "xyz")
            s = Scout(x, y, z, rnd.uniform(0, 6), 1.3)
            s.roll, s.pitch, s.fired = rnd.uniform(-3, 3), rnd.uniform(-1, 1), i % 5
            s.do = rnd.choice(("weave", "meet", "hunt", "burst", "fall"))
            f.scouts, f.balloons = [s], [Balloon(y, z + 40, x)]
            f.convoy = [Ground(kind, x + rnd.uniform(-30, 30), z + rnd.uniform(-30, 30), i % 2) for kind in TOUGH]
            f.wrecks = [(x, z + 20)]
            if i % 4 == 1:
                f.ship = Airship()
                f.ship.x, f.ship.y, f.ship.z = x + rnd.uniform(-90, 90), y + rnd.uniform(-40, 40), z + rnd.uniform(-90, 90)
                f.ship.heading, f.ship.state, f.ship.fired = rnd.uniform(0, 6.3), rnd.choice(("fly", "burn")), i % 3
                f.ship.place()
                f.scouts.append(Twin(x, y + 10, z + 30, rnd.uniform(0, 6), 1.5))
                f.chutes = [[x, y, z + rnd.uniform(15, 60)]]
            f.puffs.append([x, y, z, rnd.randrange(40), "flak"])
            if i % 3 == 0:
                f.scouts, f.balloons, f.coming, f.convoy = [], [], [], []
                f.me.x, f.me.y, f.me.z = rnd.uniform(-80, 80), rnd.uniform(2, 90), rnd.uniform(-700, 700)
            f.me.roll, f.me.pitch = rnd.uniform(-0.7, 0.7), rnd.uniform(-0.4, 0.4)
            assert len(g.draw()) == W * H * 2
    for mode in ("won", "lost"):
        g.mode, g.flight.over = mode, mode
        g.draw()
    g.mode = "results"
    g.real = {1: 10, 2: 20}
    g.draw()
    assert len(g.report()) == 3
    g = Game([500])
    g.mode, g.flight.score = "pause", 900
    g.update(DOWN, DOWN)
    assert g.keep() == [900, 0, 0, 0], "leaving keeps the score"
    g = Game([900])                                         # a progress file from the first test build
    g.mode, g.flight = "play", Flight(1, 1)
    g.flight.over, g.flight.score = "won", 4000
    g.flight.state, g.flight.since = "landed", 10 ** 6
    g.update(0, 0)
    assert g.keep()[0] == 900 and g.keep()[1] >= 4000, g.keep()
    g = Game()
    g.mode, g.since = "won", 99
    g.update(A, A)
    assert (g.mode, g.mission) == ("guide", 1), "mission 1 leads to mission 2"
    for key in (A, B):                                      # all three in a row: the total is saved at once
        g = Game([1, 2, 3, 100])
        g.run, g.mode, g.flight = [5000, 6000], "play", Flight(1, 2)
        g.flight.over, g.flight.score = "won", 7000
        g.update(0, 0)
        assert g.mode == "won" and g.keep() == [1, 2, 7000, 18000] and g.new_total, g.keep()
        g.since = 99
        g.update(UP | LEFT, UP | LEFT)                      # still steering: the screen stays
        assert g.mode == "won", g.mode
        g.update(key, key)
        assert g.mode == "end", g.mode
        g.draw()
    g.mission, g.mode, g.since = 2, "guide", 99            # then mission 3 alone: no new best total any more
    g.update(A, A)
    assert not g.new_total
    for mode in ("won", "lost"):                            # won and lost: only A and B leave
        g = Game()
        g.mode, g.since = mode, 99
        g.update(UP | DOWN | LEFT | RIGHT, UP | DOWN | LEFT | RIGHT)
        assert g.mode == mode, (mode, g.mode)
        g.update(B, B)
        assert g.mode == "title", (mode, g.mode)
    f = Flight(1, 2)                                        # the end of mission 3 says what Evil Twin did
    assert not Game.twin_beaten(f)
    f.ship, f.twin_sent, f.coming = None, True, ["twin"]
    assert not Game.twin_beaten(f)
    f.coming, f.scouts = [], [Twin(0, 100, 0, 0, 10)]
    assert not Game.twin_beaten(f)
    f.scouts[0].do = "fall"
    assert Game.twin_beaten(f)
    f.scouts = []
    assert Game.twin_beaten(f)
    g = Game()                                              # the horizon far off the screen still draws whole columns
    for wide in (1, 2):
        g.view.wide = wide
        for pitch, roll in ((-0.9, 1.0), (0.9, -1.0), (-0.6, 0.75), (0.6, 0.0), (-1.2, 0.0)):
            me = g.flight.me
            me.pitch, me.roll = pitch, roll
            g.draw()
            assert len(g.view.buf) == 480 * 222 * 2
    g = Game()                                              # the title goes round all missions, both ways
    seen = []
    for key in (RIGHT,) * 4 + (LEFT,) * 4:
        g.since = 99
        g.update(key, key)
        seen.append(g.mission)
    assert seen == [1, 2, 0, 1, 0, 2, 1, 0], seen
    print("drawing is fine")


flying()
fighting()
landing()
convoy()
airship()
drawing()
missions(int(sys.argv[1]) if len(sys.argv) > 1 else 15)
print("all checks passed")
