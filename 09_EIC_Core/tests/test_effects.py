"""Outside changes: once, allowed, and accounted for when the reply is lost."""
from pathlib import Path
import tempfile
import unittest

from eic.foundation.effects import DONE, READY, REFUSED, UNCLEAR, WAITING, Folder, Outside, Wish, outward
from eic.foundation.loop import Control
from eic.foundation.record import Record
from eic.foundation.rules import TRUE
from eic.foundation.work import Work


class Port:
    """An outside whose replies can be lost before or after it acts."""

    def __init__(self, lose=None, sure=False, blind=False):
        self.lose, self.sure, self.blind, self.held, self.sent = lose, sure, blind, {}, 0

    def send(self, key, target, body):
        self.sent += 1
        if self.lose == "before":
            raise TimeoutError("no reply")
        self.held[key] = body
        if self.lose == "after":
            raise TimeoutError("no reply")
        return dict(ok=key)

    def look(self, key, target):
        if self.blind:
            raise ConnectionError("down")
        return self.held.get(key)


WISH = Wish("post", "board", "hello", "seen", "take it down", 100)


class Effects(unittest.TestCase):
    def setup(self, port, uses=5, seconds=1000):
        self.time = 0.0
        self.record = Record()
        self.case = self.record.open("x")
        self.out = Outside(self.record, {"post": port}, clock=lambda: self.time)
        if uses:
            self.out.grant("g", "owner", "post", "board", seconds, uses)
        return self.out

    def test_made_once_however_often_it_is_asked(self):
        port = Port()
        out = self.setup(port)
        self.assertEqual([out.make(self.case, WISH) for _ in range(3)], [DONE] * 3)
        self.assertEqual(port.sent, 1)

    def test_a_lost_reply_is_settled_by_looking_and_not_by_sending_again(self):
        port = Port(lose="after")
        self.assertEqual(self.setup(port).make(self.case, WISH), DONE)
        self.assertEqual(port.sent, 1)

    def test_not_knowing_blocks_a_retry_and_anything_else_on_that_target(self):
        port = Port(lose="after", blind=True)
        out = self.setup(port)
        self.assertEqual([out.make(self.case, WISH), out.make(self.case, WISH)], [UNCLEAR, UNCLEAR])
        other = Wish("post", "board", "bye", "seen", "take it down", 100)
        self.assertEqual(out.make(self.case, other), WAITING)
        self.assertEqual(port.sent, 1)
        port.blind = False
        self.assertEqual(out.make(self.case, WISH), DONE)
        self.assertEqual(port.sent, 1)

    def test_only_an_outside_that_can_prove_absence_is_tried_again(self):
        for sure, phase, sent in ((False, UNCLEAR, 1), (True, DONE, 2)):
            port = Port(lose="before", sure=sure)
            out = self.setup(port)
            self.assertEqual(out.make(self.case, WISH), READY if sure else UNCLEAR)
            port.lose = None
            self.assertEqual((out.make(self.case, WISH), port.sent), (phase, sent))

    def test_a_crash_between_intention_and_reply_is_found_later(self):
        class Crash(BaseException):
            pass
        port = Port()
        out = self.setup(port)
        send = port.send
        def dies(*a):
            send(*a)
            raise Crash
        port.send = dies
        with self.assertRaises(Crash):
            out.make(self.case, WISH)
        port.send = send
        again = Outside(self.record, {"post": port}, clock=lambda: self.time)
        self.assertEqual([d["phase"] for d in again.duties()], [UNCLEAR])
        self.assertEqual((again.make(self.case, WISH), port.sent), (DONE, 1))

    def test_without_a_live_grant_nothing_is_sent(self):
        port = Port()
        out = self.setup(port, uses=0)
        self.assertEqual(out.make(self.case, WISH), WAITING)
        out.grant("g", "owner", "post", "board", 10)
        self.time = 11
        self.assertEqual(out.make(self.case, WISH), WAITING)
        out.grant("h", "owner", "post", "board", 10)
        out.revoke("h")
        self.assertEqual(out.make(self.case, WISH), WAITING)
        out.grant("i", "owner", "post", "elsewhere", 10)
        self.assertEqual((out.make(self.case, WISH), port.sent), (WAITING, 0))

    def test_stop_blocks_the_next_effect_and_keeps_the_duty(self):
        port = Port()
        out = self.setup(port)
        out.make(self.case, WISH)
        self.case.set("stopped")
        self.assertEqual(out.make(self.case, Wish("post", "board", "more", 1, "x", 1)), WAITING)
        self.time = 200
        self.assertTrue(out.duties(self.case)[0]["late"])

    def test_a_receipt_is_not_an_outcome(self):
        out = self.setup(Port())
        out.make(self.case, WISH)
        key = out.key(self.case, WISH)
        self.assertEqual(self.case.status(f"outcome:{key}"), "unknown")
        self.time = 150
        self.assertFalse(out.outcome(self.case, key, "ignored", "reader"))
        self.assertTrue(self.case.value(f"review:{key}")["reopen"])
        self.assertEqual(out.duties(), [])

    def test_the_loop_delivers_a_real_file_and_never_writes_over_one(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup(Port())
            out = Outside(self.record, {"write": Folder(d)})
            wish = lambda case: Wish("write", "made/a.txt", case.value("text"), "opened", "delete it", 60)
            work = lambda: Work([outward(out, "deliver", "delivered", {"text": TRUE}, wish)], ["delivered"])
            self.case.learn("text", "one", "inferred", "EIC")
            self.assertFalse(work().go(self.case, Control()).met)
            out.grant("w", "owner", "write", "made/a.txt", 60, 5)
            self.assertTrue(work().go(self.case, Control()).met)
            self.assertEqual((Path(d) / "made/a.txt").read_text(), "one")
            self.case.learn("text", "two", "inferred", "EIC")
            self.assertFalse(work().go(self.case, Control()).met)
            self.assertEqual((Path(d) / "made/a.txt").read_text(), "one")
            out.grant("v", "owner", "write", "../b", 60)
            self.assertEqual(out.make(self.case, Wish("write", "../b", "x", 1, "y", 1)), REFUSED)


if __name__ == "__main__":
    unittest.main()
