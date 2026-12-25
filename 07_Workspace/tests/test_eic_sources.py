"""Looking things up: what leaves the machine, what counts as said by a source, and reading the library on the machine."""
import bz2
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from bridge.eic import model as M, sources as Q, thoughts as T
from bridge.eic.thinking import WAYS, Thinking

try:
    from libzim.writer import Creator, Hint, Item, StringProvider
except ImportError:
    Creator = Item = None


class Discretion(unittest.TestCase):
    def test_nothing_that_points_to_a_person_is_searched_for(self):
        said = Q.discreet("anna.berg@example.org called +49 151 2345 6789 about https://example.org/x and her chest pain")
        for trace in ("@", "2345", "http"):
            self.assertNotIn(trace, said)
        self.assertIn("chest pain", said)

    def test_only_a_few_words_go_out(self):
        self.assertLessEqual(len(Q.keys("please find out what the recommended loading dose of aspirin for adults with a suspected heart attack is according to guidelines").split()), 7)

    def test_the_request_itself_never_leaves(self):
        """Every address that is called is recorded, and the request's own sentence is in none of them."""
        request, called = "My mother Erika Musterfrau, 71, has had chest pain since noon and takes warfarin", []

        def get(url, **params):
            called.append(url + str(params))
            raise Q.Unreachable("not in this test")

        class Voice:
            def say(self, *_, **__):
                return {}
        with patch.object(Q, "get", get):
            out = T.look_up(Voice(), {"text": request, "need": {}, "meaning": {}}, {"asks": "what to do about chest pain"}, "chest pain warfarin", ["encyclopedia", "medical literature"], __import__("threading").Event())
        self.assertTrue(called)
        self.assertFalse(out["found"])
        for address in called:
            for private in ("Erika", "Musterfrau", "mother", "71", "noon"):
                self.assertNotIn(private, address)

    def test_the_way_out_can_be_closed(self):
        with patch.dict(os.environ, {"EIC_LOOKUP": "none"}):
            self.assertEqual(Q.places(), [])
        with patch.dict(os.environ, {"EIC_LOOKUP": "library", "EIC_LIBRARY": "/nowhere"}):
            self.assertEqual(Q.places(), [])


class Reach(unittest.TestCase):
    """The books on this machine come first, and the world outside is asked for what they do not hold."""

    def test_every_source_there_is_can_be_reached(self):
        """A search that was written and never connected helps nobody, and nothing else complains about it."""
        with patch.object(Q, "shelf", lambda: [("a book", None)]), patch.dict(os.environ, {"EIC_LOOKUP": ""}):
            reached = {place for how in WAYS if how.startswith("look up") for place in Thinking.places(how)}
        self.assertEqual((reached, set(Q.PLACES)), (set(Q.SEARCH), set(Q.SEARCH)))

    def test_every_place_has_its_say_before_one_speaks_twice(self):
        def look(place, query, wanted="", most=3):
            return [{"title": f"{place} {i}", "url": f"https://example.org/{place}{i}", "date": "2026", "text": f"Page {i} of {place}.", "place": place, "searched": query} for i in (1, 2, 3)]

        class Voice:
            def say(self, dialogue, *a, **k):
                self.heard = getattr(self, "heard", None) or dialogue[-1]["content"]
                return {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        voice = Voice()
        with patch.object(Q, "look", look):
            T.look_up(voice, {"text": "Lay one cloud onto the other.", "need": {}, "meaning": {}, "files": [("a.npy", "numbers", [])]}, {"asks": "the movement"}, "closest points", ["library", "scientific papers"], __import__("threading").Event())
        self.assertEqual([n for n in ("library 1", "scientific papers 1", "library 2", "scientific papers 2", "library 3", "scientific papers 3") if n in voice.heard], ["library 1", "scientific papers 1", "library 2", "scientific papers 2"])

    def test_a_place_gets_the_rest_it_asks_for(self):
        waits = []
        with patch.object(Q.httpx, "get", lambda url, **k: httpx.Response(200, request=httpx.Request("GET", url))), patch.object(Q, "sleep", waits.append), patch.dict(Q._last, clear=True):
            for url in ("https://export.arxiv.org/api/query", "https://export.arxiv.org/api/query", "https://en.example.org/a", "https://en.example.org/b"):
                Q.get(url)
        for wait, right in zip(waits, (0.0, 3.0, 0.0, 0.35), strict=True):
            self.assertAlmostEqual(wait, right, delta=0.05)

    def search(self, held, outside, replies, text="What was the crater called before?", **more):
        self.asked = []

        def look(place, query, wanted="", most=3):
            self.asked.append((place, query))
            pages = {"library": held, "encyclopedia": outside}[place]
            if pages is None:
                raise Q.Unreachable("nobody answers")
            return [{"title": t, "url": f"https://example.org/{t}", "date": "2026", "text": x, "place": place, "searched": query} for t, x in pages]

        class Voice:
            def say(self, *a, **k):
                return {"found": False, "finding": "", "source": 0, "answer": "", "search": "", **(replies.pop(0) if len(replies) > 1 else replies[0])}
        with patch.object(Q, "look", look):
            return T.look_up(Voice(), {"text": text, "need": {}, "meaning": {}, **more}, {"asks": "the earlier name"}, "Vonnegut crater", ["library", "encyclopedia"], __import__("threading").Event())

    CRATER = [("Vonnegut (crater)", "Before it was named, the crater Vonnegut was referred to as e5 in the literature.")]
    AUTHOR = [("Kurt Vonnegut", "A crater on Mercury has been named in honour of Vonnegut.")]
    FOUND = {"found": True, "finding": "The crater Vonnegut was referred to as e5.", "source": 2, "answer": "e5"}

    def test_the_files_of_a_request_are_not_looked_for_in_a_library(self):
        """They are at hand and a program reads them. A word with a dot in it stays a word where no files came along."""
        text, next_ = "Work out the shift for each pair in data/pairs/00/source.npy. How do Node.js streams work?", [{"search": "data/pairs/00/source.npy Node.js shift"}, {"search": "data/pairs/00/source.npy"}, {"search": "further words"}]
        self.search(self.AUTHOR, self.CRATER, next_, text, files=[("data/pairs/00/source.npy", "numbers", [])])
        self.assertEqual(self.asked, [("library", "Vonnegut crater"), ("library", "shift"), ("encyclopedia", "shift")])
        self.assertEqual(next_, [{"search": "further words"}])      # both replies were heard, and the second left nothing to look for
        self.search(self.AUTHOR, [], [{"search": "Node.js streams"}], text)
        self.assertIn(("library", "Node.js streams"), self.asked)

    def test_a_method_may_be_drawn_from_several_sources(self):
        """Nobody describes it in one place. What the sources leave out is still not taken from the voice."""
        pages = [("Closest points", "The iterative closest point algorithm matches every point with its nearest neighbour and repeats this until nothing moves.\nIt was described in 1992 by two groups."),
                 ("Procrustes problem", "The rotation that fits best follows from the singular value decomposition of the covariance matrix.\nThe name comes from a robber in a Greek myth.")]
        said = {"found": True, "source": 1, "answer": "Match, rotate and repeat", "finding": "Match every point with its nearest neighbour, take the rotation from the singular value decomposition of the covariance matrix, and repeat until nothing moves."}
        out = self.search(pages, [], [said], "Move the first cloud onto the second one.", files=[("a.npy", "numbers", [])])
        self.assertEqual(([x["title"] for x in out["sources"]], out["bare"]), (["Closest points", "Procrustes problem"], None))
        self.assertEqual({q["words"][:14] for q in out["quotes"]}, {"The iterative ", "The rotation t"})
        self.assertEqual(self.asked, [("library", "Vonnegut crater")])
        asked = self.search(pages, [], [said], "Which rotation fits best?")            # what follows from two things stands in two places for a question too. An answer that the passages do not name is none of theirs
        self.assertEqual((asked["found"], asked["bare"], [x["title"] for x in asked["sources"]]), (True, None, ["Closest points", "Procrustes problem"]))
        named = self.search(pages, [], [{**said, "answer": "the singular value decomposition"}], "Which rotation fits best?")
        self.assertEqual((named["found"], named["bare"]), (True, "the singular value decomposition"))
        made_up = {**said, "finding": "Match neighbours with a neural network that was trained on a million scanned rooms, and refine by gradient descent over six angles."}
        self.assertFalse(self.search(pages, [], [made_up], "Move the first cloud onto the second one.", files=[("a.npy", "numbers", [])])["found"])
        self.assertFalse(self.search(pages, [], [made_up], "Which rotation fits best?")["found"])

    def test_what_the_library_holds_is_not_asked_outside(self):
        out = self.search(self.CRATER, self.AUTHOR, [{**self.FOUND, "source": 1}])
        self.assertEqual((out["found"], self.asked), (True, [("library", "Vonnegut crater")]))

    def test_what_the_library_does_not_say_is_asked_outside_with_the_same_words(self):
        out = self.search(self.AUTHOR, self.CRATER, [{}, self.FOUND])
        self.assertEqual((out["found"], out["bare"], self.asked), (True, "e5", [("library", "Vonnegut crater"), ("encyclopedia", "Vonnegut crater")]))

    def test_an_empty_library_sends_the_whole_search_outside(self):
        out = self.search([], self.CRATER, [{**self.FOUND, "source": 1}])
        self.assertEqual((out["found"], self.asked[-1]), (True, ("encyclopedia", "Vonnegut crater")))

    def test_who_does_not_answer_is_not_asked_again(self):
        out = self.search(self.AUTHOR, None, [{"search": "names of craters"}, {"search": "Mercury geology"}, {}])
        self.assertFalse(out["found"])
        self.assertEqual([p for p, _ in self.asked].count("encyclopedia"), 1)
        self.assertEqual(out["silent"], ["nobody answers"])

    def test_a_place_that_has_had_enough_is_left_alone(self):
        calls = []

        def get(url, **k):
            calls.append(url)
            return httpx.Response(429, request=httpx.Request("GET", url))
        with patch.object(Q.httpx, "get", get), patch.dict(Q._closed, clear=True):
            for _ in range(3):
                with self.assertRaises(Q.Unreachable):
                    Q.get("https://busy.example/api")
        self.assertEqual(len(calls), 1)


class Evidence(unittest.TestCase):
    PAGES = [{"title": "Liao dynasty", "text": "The Liao dynasty was an imperial dynasty of China.\nIt existed between 916 and 1125 and was founded by Abaoji."}, {"title": "Song dynasty", "text": "The Song dynasty ruled from 960 to 1279."}]

    def test_a_finding_counts_only_with_the_passage_that_carries_it(self):
        self.assertEqual(Q.carrying("The Liao dynasty was founded by Abaoji.", "Abaoji", self.PAGES, 0)[0], (0, "It existed between 916 and 1125 and was founded by Abaoji."))
        self.assertEqual(Q.carrying("The Song dynasty ruled from 960.", "960", self.PAGES, 0)[0][0], 1)         # the wrong source was named, and the right one is found

    def test_a_yes_that_a_source_bears_out_counts_like_a_no(self):
        """Every rare word of an answer has to stand in the passage that it was read in. "No" has two letters and was let through, "Yes" has three and never was."""
        pages = [{"title": "Ada Lumen", "text": "Ada Lumen was a Norse poet of the ninth century.", "url": "a"}, {"title": "Bo Riven", "text": "Bo Riven was a Norse painter who lived in Bergen.", "url": "b"}]
        for answer in ("Yes", "No", "Yes, she was.", "True", "Norse"):
            self.assertEqual(Q.carrying("Ada Lumen was a Norse poet.", answer, pages, 0)[0][0], 0, answer)
        self.assertEqual(Q.carrying("Ada Lumen was a Norse poet.", "Danish", pages, 0), [])
        self.assertEqual([Q.needed(x) for x in ("Yes, both were Norse.", "No", "550 hp", "Bergen")], [set(), set(), {"550", "hp"}, {"bergen"}])
        self.assertEqual([i for i, _ in Q.gathered("Ada Lumen was a Norse poet, and Bo Riven was a Norse painter.", pages)], [0, 1])          # what follows from two things stands in two places

    def test_what_a_request_brings_along_is_told_apart_from_what_it_asks(self):
        """A question came with ten paragraphs, and the answer stood in the fourth. Whoever reads all of it at one look reads over it."""
        tale = " It has been written about in many books, and people still tell of it in the evenings when the work is done."
        told = [f"{name}\n{name} is a {what} from {place}.{tale * 3}" for name, what, place in (("Mara Venn", "weaver", "Ostend"), ("Tobin Hale", "baker", "Ghent"), ("Ilse Drum", "pilot", "Bergen"))]
        asks = "What did Ilse Drum fly?\n(A) kites\n(B) mail\n\nEnd with a line that holds only the final answer."
        material, rest = Q.sent("\n\n".join(told) + "\n\n" + asks)
        self.assertEqual(([(title, where) for title, where, _ in material], rest), ([("Mara Venn", "part 1 of your text"), ("Tobin Hale", "part 2 of your text"), ("Ilse Drum", "part 3 of your text")], asks))
        self.assertEqual(material[2][2][0], f"Ilse Drum is a pilot from Bergen.{tale * 3}")
        found = Q.within(material, "Ilse Drum fly", "What did Ilse Drum fly?")
        self.assertEqual((found[0]["title"], found[0]["url"], found[0]["place"], found[0]["date"]), ("Ilse Drum", "part 3 of your text", Q.SENT, ""))
        self.assertIn("pilot from Bergen", found[0]["text"])
        self.assertEqual([p["url"] for p in Q.within(material, "Ilse Drum fly", "What did Ilse Drum fly?", most=1, been={"part 3 of your text"})], [next(p["url"] for p in found[1:])])       # nobody reads a page twice
        for nothing in ("What is 17 times 23?", "\n\n".join(told + told), asks):                  # taken in at one look, or it only tells and asks nothing
            self.assertEqual(Q.sent(nothing), ([], nothing))
        long = f"A long tale without a name.{tale * 14}"                # what goes on for long is read in sections
        self.assertEqual([where for _, where, _ in Q.sent(f"{long}\n\nWho tells of it?")[0]], ["part 1 of your text"])
        self.assertEqual(len(Q.sent("\n".join([long] * 2) + "\n\nWho tells of it?")[0]), 2)

    def test_a_document_is_read_page_by_page_and_a_long_page_in_runs(self):
        line = "The pump is checked every morning before the first patient is connected to it."
        parts = Q.pages("manual.pdf", ["Pump manual\nChapter 1", "", "\n".join([line] * 30)])
        self.assertEqual(parts[0], ("manual.pdf", "page 1 of manual.pdf", ["Pump manual\nChapter 1"]))
        self.assertEqual([where for _, where, _ in parts[1:]], ["page 3 of manual.pdf, part 1", "page 3 of manual.pdf, part 2", "page 3 of manual.pdf, part 3"])
        self.assertTrue(all(len(held[0]) <= 1100 and held[0].startswith("The pump") and held[0].endswith("to it.") for _, _, held in parts[1:]))          # whole lines, and none of them twice
        self.assertEqual(sum(held[0].count(line) for _, _, held in parts[1:]), 30)
        found = Q.within(Q.pages("manual.pdf", ["The pump is checked every morning.", "The alarm sounds at 300 mmHg of pressure in the line."]), "alarm pressure", "At which pressure does the alarm sound?", most=1)
        self.assertEqual((found[0]["url"], found[0]["title"], found[0]["place"]), ("page 2 of manual.pdf", "manual.pdf", Q.SENT))

    def test_what_no_source_says_is_not_evidence(self):
        self.assertEqual(Q.carrying("The Liao dynasty was founded by Temujin.", "Temujin", self.PAGES, 0), [])
        self.assertEqual(Q.carrying("Penicillin was discovered by Fleming in 1928.", "1928", self.PAGES, 0), [])

    def test_every_passage_shown_stands_in_its_source(self):
        for i, words in Q.carrying("The Liao dynasty existed between 916 and 1125.", "1125", self.PAGES):
            self.assertIn(words, self.PAGES[i]["text"])

    def test_a_document_is_entered_at_the_door_with_what_could_not_be_read_of_it(self):
        """A study came as a scan of 34 pages: 16 of text, and 18 of figures of which only the captions could be read. Nobody further on was told that it had come, nor that half of it was pictures."""
        text = "The engine was run at full thrust and the noise was taken at six places. " * 20
        about = Q.came("study.pdf", ["A study of engine noise\nSummary", text, text, "Figure 1", "Figure 2. Levels", text, "Fig 3"])
        self.assertEqual((about["pages"], about["thin"], about["begins"][:31]), (7, [1, 4, 5, 7], "A study of engine noise Summary"))             # thin beside the full pages of the same document
        said = Q.entered(about)
        self.assertTrue(said.startswith("study.pdf: 7 pages. Pages 1, 4, 5 and 7 hold hardly any text. If figures or tables stand there, they could not be read.\nIt begins: A study of engine noise"))
        self.assertEqual((Q.came("note.txt", ["Two lines.\nNo more."])["thin"], Q.entered(Q.came("scan.pdf", ["", ""]))), ([], "scan.pdf: 2 pages. No text could be read from it."))        # a short document is not thin beside itself
        self.assertEqual((Q.spans([3, 7, 8, 9, 12]), Q.spans([5, 6, 8]), Q.spans([4])), ("3, 7 to 9 and 12", "5, 6 and 8", "4"))
        self.assertEqual(Q.standing(["page 3 of a.pdf", "page 7 of a.pdf, part 1", "page 7 of a.pdf, part 2", "page 8 of a.pdf", "page 9 of a.pdf", "page 1 of b.txt"]), "pages 3 and 7 to 9 of a.pdf; page 1 of b.txt")

    def test_the_points_in_a_name_end_no_sentence(self):
        text = "The book was signed by M. S. Subbulakshmi and by U.S. President Eisenhower. Dr. Adams had turned 66 that day."
        self.assertEqual(Q.sentences(text), [text[:75], text[76:]])

    def test_what_a_request_is_about_stands_in_what_it_asks(self):
        """The story before it and the choices behind it lead a search astray."""
        story = "A 40-year-old man comes to the emergency department. He has had a fever since Monday and a rash on both arms. "
        self.assertEqual(Q.asking(story + "Which of the following is the most likely cause of the rash?\nA. Measles\nB. A drug\n\nEnd with a line that holds only the final answer."),
                         "He has had a fever since Monday and a rash on both arms. Which of the following is the most likely cause of the rash?")
        self.assertEqual(Q.asking("Who was the inventor of the Barbie Doll\n\nEnd with a line that holds only the final answer, like this: Answer: …"), "Who was the inventor of the Barbie Doll")
        self.assertEqual(Q.asking("In what year was U.S. President Eisenhower born, and where did he grow up?"), "In what year was U.S. President Eisenhower born, and where did he grow up?")
        self.assertEqual(Q.asking("Write a poem on the sea. It has to rhyme. Leave out ships."), "Write a poem on the sea. It has to rhyme.")
        self.assertEqual(Q.asking('Is the following sentence plausible? "Ada Lumen flew a kite over the pier."\n\nEnd with a line that holds only the final answer.'), 'Is the following sentence plausible? "Ada Lumen flew a kite over the pier."')      # the books were searched for "following sentence plausible"

    def test_names_lead_the_search(self):
        self.assertIn("Kurt Vonnegut", Q.names("What was the crater on Mercury named after Kurt Vonnegut called before?"))


@unittest.skipIf(Creator is None, "libzim is not installed")
class Spread(unittest.TestCase):
    """Which pages of a document lie before whoever answers."""

    def test_every_part_of_what_is_asked_has_a_page_before_one_has_two(self):
        """A request named five things to take from a report of 44 pages, in statements and without a question mark. The pages laid before whoever wrote were chosen by the words of its first two sentences,
        which named none of the five, and counted together. The last thing asked stood in tables on four pages. None was laid out, and the answer said that the report holds no such figures."""
        texts = ["Income rose in the quarter, and income from fees rose with it.", "Income from lending fell in the quarter while income from trading rose.", "The margin on lending held in the quarter.", "Staff numbers stayed as they were.",
                 "Table 4. Regions. North 4.1 Harbour 7.3 Uplands 2.2", "The margin on lending by line of business, with the income beside it.", "Costs of the head office.", "Table 5. Regions and their costs. North 1.0 Harbour 2.0"]
        request = "I am preparing a briefing for the board from this report. Give me the income and how it changed in the quarter, the margin on lending, and whether anything in here says how the Harbour region is doing."
        material, page = Q.pages("report.pdf", texts), lambda *numbers: [f"page {n} of report.pdf" for n in numbers]
        self.assertEqual(Q.facets(request), ["I am preparing a briefing for the board from this report.", "Give me the income and how it changed in the quarter", "the margin on lending", "and whether anything in here says how the Harbour region is doing."])
        self.assertEqual(Q.spread(material, request), page(3, 2, 5, 6, 1, 8))              # the whole request first, then each part in turn: the income, and third the one table that names the region.
        asks = Q.asking(request)                    # Page 2 stands before page 1, as both say as much about the income and page 2 says more about the whole. Pages 4 and 7 hold none of its words and are laid out for nothing
        self.assertEqual([p["url"] for p in Q.within(material, Q.keys(asks, 40), asks, most=len(material))].index(page(5)[0]), 4)           # counted together, that table came fifth of eight
        self.assertEqual(Q.spread(material, "How did the income change in the quarter?"), page(1, 2, 3, 6))             # one thing asked: the pages that say most about it, as before
        self.assertEqual(Q.spread(material, "Tell me about the Harbour quarter."), page(5, 8, 1, 2, 3))            # a rare word counts more than one that stands on many pages
        self.assertEqual((Q.spread(material, ""), Q.spread([], request)), ([], []))
        long = Q.facets(" ".join(f"Sentence number {n} names thing {n}." for n in range(1, 21)))
        self.assertEqual([part.split()[2] for part in long], [str(n) for n in (1, 2, 3, 4, *range(9, 21))])            # of a long request the beginning and the end, where people say what they want
        self.assertEqual(Q.facets("The backlog fell from 14,415 to 10,684.5 units; say why, and what it cost."), ["The backlog fell from 14,415 to 10,684.5 units, say why, and what it cost."])         # a part with one word to search for goes with the one before it, and the comma in a number parts nothing


class Library(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Page(Item):
            def __init__(self, title, body):
                super().__init__()
                self.title, self.body = title, body

            def get_path(self):
                return self.title.replace(" ", "_")

            def get_title(self):
                return self.title

            def get_mimetype(self):
                return "text/html"

            def get_contentprovider(self):
                return StringProvider(f"<html><head><title>{self.title}</title></head><body><h1>{self.title}</h1>{self.body}</body></html>")

            def get_hints(self):
                return {Hint.FRONT_ARTICLE: True}

        def printed(folder, name, pages):
            with Creator(Path(folder) / f"{name}.zim").config_indexing(True, "eng") as book:
                for title, body in pages.items():
                    book.add_item(Page(title, body))
                for key, value in (("Title", "Small"), ("Language", "eng"), ("Description", "A test"), ("Creator", "test"), ("Publisher", "test"), ("Date", "2026-05-01"), ("Name", "small")):
                    book.add_metadata(key, value)
        cls.folder, cls.printed, cls.page = tempfile.TemporaryDirectory(), staticmethod(printed), Page
        printed(cls.folder.name, "small_2026-05", {"Aconcagua": "<p>Aconcagua is a mountain in Argentina.</p><h2>Height</h2><p>At 6961 metres it is the highest mountain in the Western Hemisphere.</p><script>alert('no')</script>",
                                                   "Mont Blanc": "<p>Mont Blanc is the highest mountain in the Alps, at 4806 metres.</p>"})

    @classmethod
    def tearDownClass(cls):
        Q._shelf.clear()
        cls.folder.cleanup()

    def test_the_page_that_says_most_comes_first_and_without_the_machinery(self):
        with patch.dict(os.environ, {"EIC_LIBRARY": self.folder.name}):
            self.assertIn("library", Q.places())
            found = Q.look("library", "highest mountain Western Hemisphere", "Which mountain is the highest in the Western Hemisphere?")
        self.assertEqual((found[0]["title"], found[0]["date"], found[0]["place"]), ("Aconcagua", "2026-05", "library"))
        self.assertIn("6961 metres", found[0]["text"])
        self.assertNotIn("alert", found[0]["text"])

    def test_a_word_that_no_page_holds_does_not_hide_the_right_page(self):
        """The books list only pages that hold every word. One name too many, and nothing was found at all."""
        with patch.dict(os.environ, {"EIC_LIBRARY": self.folder.name}):
            self.assertEqual(Q.look("library", "Hodges metres mountain Alps", "How high is it?")[0]["title"], "Mont Blanc")
            self.assertEqual(Q.look("library", "Aconcagua Hodges nonsense", "What is it?")[0]["title"], "Aconcagua")


    def test_a_page_is_read_in_the_book_that_holds_most_of_it(self):
        """One book prints all articles, but only how they begin. It must not hide the whole article that another book has."""
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"EIC_LIBRARY": folder}):
            more = "".join(f"<p>In {year} its glaciers were measured again by the people of the valley.</p>" for year in range(1800, 1990))
            self.printed(folder, "a_beginnings_2026-09", {"Mont Blanc": "<p>Mont Blanc is the highest mountain in the Alps.</p>", "Dent Blanche": "<p>The Dent Blanche is a mountain in the Pennine Alps of 4357 metres.</p>"})
            self.printed(folder, "whole_2026-05", {"Mont Blanc": f"<p>Mont Blanc is a mountain between France and Italy.</p>{more}<p>Mont Blanc was first climbed in 1786 by Jacques Balmat.</p>"})
            found = Q.look("library", "Mont Blanc Alps climbed", "Who was the first to climb Mont Blanc, the highest mountain in the Alps?")
            self.assertEqual([(f["title"], f["date"]) for f in found if f["title"] == "Mont Blanc"], [("Mont Blanc", "2026-05")])
            self.assertIn("Jacques Balmat", found[0]["text"])
            found = Q.look("library", "Dent Blanche metres", "How high is the Dent Blanche?")
            self.assertEqual((found[0]["title"], found[0]["date"]), ("Dent Blanche", "2026-09"))
        Q._shelf.clear()

    def test_a_long_question_is_searched_for_with_its_rarest_words(self):
        """Of the question about the third Black man to become a city commissioner of Portland only "name man became third Black" was searched for, and what it is about came too late to count."""
        asked = "What is the name of the man who became the third Black man to serve as a Portland city commissioner in Oregon?"
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"EIC_LIBRARY": folder}):
            pages = {f"Man {k}": f"<p>The name of this man became known when he was the third Black man in race {k}.</p>" for k in range(12)}
            self.printed(folder, "all_2026-09", {**pages, "Mingus Mapps": "<p>Mingus Mapps was elected commissioner of Portland, Oregon in 2020.</p>",
                                                 "Portal:Oregon": "<p>Portland, Oregon: every city commissioner became known by name, and the third Black man too.</p>"})
            found = Q.glance(asked)["pages"]
            self.assertEqual(found[0]["title"], "Mingus Mapps")
            self.assertNotIn("Portal:Oregon", [f["title"] for f in found])
        Q._shelf.clear()

    def test_a_page_is_found_by_its_name_as_it_is_written(self):
        """Asked about Mount Everest's height the search never came upon the page Mount Everest. From Edward S. Morse it had dropped the S, and the one name that told anything stood behind the eighteenth word."""
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"EIC_LIBRARY": folder}):
            self.printed(folder, "all_2026-09", {"Mount Everest": "<p>Mount Everest is the highest of them all.</p>", "Mount": "<p>Mount may refer to: a mountain, or a horse.</p>", "Edward S. Morse": "<p>He used the rays of the sun.</p>",
                                                 "Edward Morse": "<p>Edward Morse may refer to several people of Salem who warmed and ventilated apartments.</p>", "Émile Ollivier": "<p>He had an opponent, Léon Gambetta.</p>", "Lord": "<p>A lord is a person.</p>",
                                                 **{f"Survey {k}": f"<p>A survey of the height of mountain {k} was conducted by the Chinese in the year {1950 + k}.</p>" for k in range(12)}})
            for asked, page in (("In what year was the Chinese survey conducted that found 29,029.24 feet for Mount Everest's height?", "Mount Everest"), ("In 1881, Edward S. Morse of Salem patented a way of warming and ventilating apartments using what?", "Edward S. Morse"),
                                ("Who was the person who spoke out against naming a new Imperial Lord Privy Seal, which put him in direct conflict with the regime's de facto prime minister, Émile Ollivier?", "Émile Ollivier")):
                titles = [f["title"] for f in Q.glance(asked, 5)["pages"]]
                self.assertIn(page, titles, asked)
                self.assertFalse({"Mount", "Edward Morse"} & set(titles))              # pages that only tell others apart
        Q._shelf.clear()
        self.assertEqual(Q.tokens("Everest's 1st height: 29,029.24 feet, in 1,2 or 1975"), ["everest", "1", "height", "29029.24", "feet", "in", "1", "2", "or", "1975"])

    def test_the_page_a_question_names_comes_before_others_that_hold_its_words(self):
        """Which major river flows through Paris? What was shown were Sarju, Grand River and Little Androscoggin River."""
        asked, titles = "What major river flows through Paris?", ["Grand River", "Paris", "Hill"]
        held = [["This is the major river that flows through Paris, Ontario."], ["Paris lies on a river that flows through many hills."], ["A hill is no mountain."]]
        self.assertEqual(Q.weigh(held, asked, titles=titles), [0, 1, 2])
        self.assertEqual(Q.weigh(held, asked, titles=titles, text=asked), [1, 0, 2])
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"EIC_LIBRARY": folder}), patch.object(Q, "weigh", side_effect=Q.weigh) as weighed:
            self.printed(folder, "all_2026-09", {t: f"<p>{p[0]}</p>" for t, p in zip(titles, held)})
            self.assertIn("Paris", [f["title"] for f in Q.glance(asked)["pages"]])
            self.assertEqual(weighed.call_args.args[-1], asked)                                 # and the text itself is what the names are looked for in
        Q._shelf.clear()
        named = lambda text: [t for t in ("Mount Everest", "Everest", "Mount", "Height", "Paris (city)", "Paris", "Bank of England", "England", "seal") if Q.by_name(t, text)]
        self.assertEqual(named("What is Mount Everest's height?"), ["Mount Everest"])
        self.assertEqual(named("In 1900, Paris saw the Bank of England fail."), ["Paris (city)", "Paris", "Bank of England", "England"])
        self.assertEqual(named("Who was Paris Hilton? She had a seal."), [])

    def test_a_page_is_found_under_the_name_that_the_request_calls_it_by(self):
        """What is the horsepower of one model of an engine? The books keep the model's name and lead from it to the page about the engine, which lists every model. That page came fourth, behind three that hold "horsepower" more often, and three are read."""
        pages = {"Harrow H-12 Gale": "<p>The Harrow H-12 Gale is a radial engine.</p><h2>Variants</h2><ul><li>H-12-29: 450 hp (340 kW)</li><li>H-12-30: 550 hp (410 kW)</li><li>H-12-31: 600 hp (450 kW)</li></ul>",
                 "Harrow Canada HX100": "<p>The Harrow Canada HX100 is a family of engines of 1,800 to 5,000 shaft horsepower. Harrow raised its horsepower with every model.</p>",
                 "Gale warning": "<p>A gale warning tells ships of a gale. The station at Harrow has an engine of 40 horsepower for its gale siren.</p>",
                 "Horsepower": "<p>Horsepower is a unit of power. The horsepower of an engine is measured on a brake. Harrow engines are sold by horsepower.</p>",
                 "Harrow": "<p>Harrow is a maker of engines. Its Gale engines and their horsepower made it known.</p>"}
        asked = "What is the horsepower of the Harrow H-12-30 Gale?"
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"EIC_LIBRARY": folder}):
            with Creator(Path(folder) / "all_2026-09.zim").config_indexing(True, "eng") as book:
                for title, body in pages.items():
                    book.add_item(self.page(title, body))
                book.add_redirection("Harrow_H-12-30_Gale", "Harrow H-12-30 Gale", "Harrow_H-12_Gale", {Hint.FRONT_ARTICLE: True})
                for key, value in (("Title", "Small"), ("Language", "eng"), ("Description", "A test"), ("Creator", "test"), ("Publisher", "test"), ("Date", "2026-09-01"), ("Name", "small")):
                    book.add_metadata(key, value)
            found = Q.look("library", "Harrow H-12-30 Gale horsepower", asked, most=1)
        Q._shelf.clear()
        self.assertEqual(found[0]["title"], "Harrow H-12 Gale")
        self.assertIn("H-12-30: 550 hp", found[0]["text"])

    def test_a_book_of_texts_tells_what_the_others_leave_out(self):
        """For most articles there was only the introduction. In 34 of 100 questions about facts the answer stood further down in the article."""
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"EIC_LIBRARY": folder}):
            self.printed(folder, "a_beginnings_2026-09", {"Galip Ulsoy": "<h1>Galip Ulsoy</h1><p>Galip Ulsoy is a professor of mechanical engineering at the University of Michigan.</p>"})
            text = ("# Galip Ulsoy\nGalip Ulsoy is a professor of engineering at Michigan, as it was written a year before.\n## Honours\nHe has received these medals & prizes:\n- Rudolf Kalman Award, 2003\n- Charles Russ Richards Memorial Award, 2013\n"
                    "### Books\n| Year | Title |\n| --- | --- |\n| 1989 | Microcomputer Applications |\n| 2012 | Automotive Control Systems |")
            book = sqlite3.connect(Path(folder) / "texts.book")
            book.executescript("CREATE TABLE page(title TEXT PRIMARY KEY, block INTEGER) WITHOUT ROWID; CREATE TABLE block(id INTEGER PRIMARY KEY, held BLOB)")
            book.execute("INSERT INTO block VALUES (1, ?)", (bz2.compress(f"Someone else\n# Someone else\nNobody asked.\0Galip Ulsoy\n{text}\0One more\n# One more\n## Life\nNobody asked for this either.".encode()),))
            book.executemany("INSERT INTO page VALUES (?, 1)", [("Someone else",), ("Galip Ulsoy",), ("One more",)])
            book.commit()
            book.close()
            self.assertEqual(Q.rest("Galip Ulsoy", ["[Galip Ulsoy] Galip Ulsoy is a professor."]),
                             ["[Honours] He has received these medals & prizes:", "[Honours] Rudolf Kalman Award, 2003; Charles Russ Richards Memorial Award, 2013", "[Books] Year: 1989; Title: Microcomputer Applications", "[Books] Year: 2012; Title: Automotive Control Systems"])
            self.assertEqual(Q.rest("Nobody", []), [])
            found = Q.look("library", "Galip Ulsoy Charles Russ Richards Memorial Award", "In what year did Galip Ulsoy receive the Charles Russ Richards Memorial Award?")
            self.assertIn("Charles Russ Richards Memorial Award, 2013", found[0]["text"])
            self.assertIn("mechanical engineering", found[0]["text"])
            self.assertNotIn("a year before", found[0]["text"])
        Q._shelf.clear()

    def test_the_sentence_that_answers_is_shown_though_its_paragraph_is_long(self):
        """The page was the right one. The short paragraphs, which name a thing and say nothing of it, were shown, and the long one with the answer found no room any more."""
        page = ["Ranuccio Bianchi Bandinelli was an Italian archaeologist and art historian.", "[Biography] Bianchi Bandinelli was born in Siena.", "[Works] Dialoghi di archeologia, editor.",
                "[Career] " + "He taught a new breed of scholars who were at home in history. " * 14 + "In 1967 he founded the Dialoghi di archeologia with his students. " + "He left the university soon after that and lived in the country. " * 5,
                "[Medal] " + "; ".join(f"{1950 + k} {name} of {town}" for k, name, town in zip(range(60), ["Anna Berg", "Carl Dorn", "Eva Falk"] * 20, ["Lund", "Bonn", "Graz", "Bern"] * 15)).replace("1987 Carl Dorn of Bonn", "1987 Gordon Plotkin of Edinburgh")]
        shown = Q.best(page, "In which year did Ranuccio Bianchi Bandinelli found the Dialoghi di archeologia with his students?", 400)
        self.assertRegex(shown, r"\[Career\] .*In 1967 he founded the Dialoghi di archeologia with his students\.")
        self.assertLess(len(shown), 460)
        shown = Q.best(page, "When did Gordon Plotkin get the medal?", 400)         # a list has no sentences, so it is parted between its entries
        self.assertIn("1987 Gordon Plotkin of Edinburgh", shown)
        self.assertLess(len(shown), 460)
        self.assertEqual(" ".join(Q.pieces(page[4])), page[4].removeprefix("[Medal] "))


class Tables(unittest.TestCase):
    """Much of what an encyclopedia knows stands only in a table or in the box of facts beside the text."""
    read = staticmethod(lambda page: Formulas.read(page))

    def test_every_value_in_a_row_says_what_it_is(self):
        out = self.read("<h2>Grades</h2><table class='wikitable'><caption>Strength of the acid</caption><tr><th>Share</th><th>Density</th><th>Name</th></tr>"
                        "<tr><td rowspan='2'>29–32%</td><td>1.25</td><td>battery acid<sup class='reference'>[4]</sup></td></tr><tr><td>1.28</td><td><ul><li>filling acid</li><li>old acid</li></ul></td></tr></table><p>The strongest one is sold in drums of steel.</p>")
        self.assertEqual(out, ["[Grades] Strength of the acid: Share: 29–32%; Density: 1.25; Name: battery acid", "[Grades] Strength of the acid: Share: 29–32%; Density: 1.28; Name: filling acid, old acid",
                               "[Grades] The strongest one is sold in drums of steel."])

    def test_a_box_of_facts_is_drawn_together(self):
        self.assertEqual(self.read("<h1>Barbie</h1><table class='infobox'><tr><th colspan='2'>Barbie</th></tr><tr><th>Type</th><td>Fashion doll</td></tr><tr><th>Invented by</th><td><a>Ruth Handler</a></td></tr></table>"),
                         ["[Barbie] Type: Fashion doll; Invented by: Ruth Handler"])

    def test_the_opening_of_a_page_is_read_before_the_box_and_the_notes_above_it(self):
        """Asked whether a baseball player can have earned a red card, EIC was shown the note on his family name, whose son he is and his awards, and never the sentence that says what he is. Note and box stand above that sentence in the page."""
        page = ("<h1>Fernando Tatís Jr.</h1><div class='hatnote navigation-not-searchable'>In this name that follows naming customs, the first surname is Tatís and the second one is Medina.</div>"
                "<table class='infobox'><tr><th colspan='2'>Fernando Tatís Jr.</th></tr><tr><th>Team</th><td>San Diego Padres</td></tr><tr><th>Born</th><td>January 2, 1999</td></tr></table>"
                "<p>Fernando Gabriel Tatís Medina Jr. is a Dominican professional baseball right fielder for the San Diego Padres.</p><p>He is the son of a former player of the same name.</p>"
                "<h2>Career</h2><div class='hatnote'>Main article: The 2021 season of the San Diego Padres</div><p>He was named an All-Star in the year 2021.</p><table><tr><th>Year</th><th>Runs</th></tr><tr><td>2021</td><td>99</td></tr></table>")
        self.assertEqual(self.read(page), ["[Fernando Tatís Jr.] Fernando Gabriel Tatís Medina Jr. is a Dominican professional baseball right fielder for the San Diego Padres.", "[Fernando Tatís Jr.] Fernando Tatís Jr.; Team: San Diego Padres; Born: January 2, 1999",
                                           "[Fernando Tatís Jr.] He is the son of a former player of the same name.", "[Career] He was named an All-Star in the year 2021.", "[Career] Year: 2021; Runs: 99"])
        self.assertEqual(self.read("<h1>Barbie</h1><div class='hatnote'>For the film, see <p>Barbie is a fashion doll made by an American company.</p>"), ["[Barbie] Barbie is a fashion doll made by an American company."], "a note that was never closed ends where the text goes on")
        self.assertEqual(self.read("<div class='hatnote'>See elsewhere.</div><div class='shortdescription'>A doll</div><table class='infobox'><tr><th>Type</th><td>Fashion doll</td></tr></table>"), ["Type: Fashion doll"], "a page without a sentence keeps its box")

    def test_a_name_is_found_however_its_accents_are_typed(self):
        """Most people type Tatis for Tatís. The page was found, and no sentence of it counted as being about him."""
        asked = 'Is the following sentence plausible? "Fernando Tatis Jr. earned a red card."'
        self.assertEqual(Q.tokens("Émile Tatís’s 2nd naïve café"), ["emile", "tatis", "2", "naive", "cafe"])
        self.assertTrue(Q.by_name("Fernando Tatís Jr.", asked))
        self.assertFalse(Q.by_name("Fernando Tatís", asked), "the father is another page")
        paragraphs = ["[Fernando Tatís Jr.] Tatís Jr. is a baseball player of the Padres.", *[f"[Season {n}] In season {n} a red card was shown to somebody else in another sport." for n in range(40)]]
        self.assertIn("baseball player", Q.best(paragraphs, asked, 300))

    def test_a_table_that_only_puts_things_side_by_side_is_read_as_text(self):
        """And the name of a place on the page is said, as nobody finds it in another way."""
        out = self.read("<h2>Matches</h2><div><table role='none'><tr><td><span class='anchor' id='match20'></span> 22 April</td></tr></table><table role='none'><tr><td>Chennai won by 27 runs<br>M Chinnaswamy Stadium, Bangalore</td></tr></table></div><hr><p>Rain fell on the day before.</p>")
        self.assertEqual(out[0], "[Matches] match 20 22 April Chennai won by 27 runs M Chinnaswamy Stadium, Bangalore")

    def test_a_table_that_only_leads_to_other_pages_is_left_out(self):
        self.assertEqual(self.read("<p>The river is long and it flows to the east.</p><table class='navbox'><tr><td>Other rivers of the same country</td></tr></table><p>It floods the land in every spring.</p>"),
                         ["The river is long and it flows to the east.", "It floods the land in every spring."])

    def test_a_table_within_a_cell_belongs_to_the_cell(self):
        out = self.read("<table class='infobox'><tr><th>Career</th><td><table><tr><th>Team</th><td>Chennai</td></tr><tr><th>Runs</th><td>62</td></tr></table></td></tr><tr><th>Born</th><td>1986</td></tr></table>")
        self.assertEqual(out, ["Career: Team: Chennai; Runs: 62; Born: 1986"])


class Formulas(unittest.TestCase):
    """An equation keeps its meaning when a page is turned into lines of text."""

    @staticmethod
    def read(page):
        return Q.read(page)

    def test_fractions_powers_roots_and_names_keep_their_place(self):
        i, n, o, row = (lambda x: f"<mi>{x}</mi>"), (lambda x: f"<mn>{x}</mn>"), (lambda x: f"<mo>{x}</mo>"), (lambda *x: f"<mrow>{''.join(x)}</mrow>")
        cases = {
            row(i("p"), o("="), n("0.61078"), i("exp"), o("\u2061"), o("("), f"<mfrac>{row(n('17.27'), o('('), i('T'), o('−'), n('273.15'), o(')'))}{row(i('T'), o('−'), n('35.85'))}</mfrac>", o(")")): "p = 0.61078 exp((17.27(T − 273.15))/(T − 35.85))",
            row(i("E"), o("="), i("σ"), f"<msup>{i('T')}{n('4')}</msup>"): "E = σT^4",
            row(i("s"), o("="), f"<msqrt>{row(i('a'), o('+'), i('b'))}</msqrt>"): "s = sqrt(a + b)",
            row(f"<msub>{i('V')}{row(i('max'))}</msub>", i("a")): "V_max a",
            f"<mover>{i('x')}{o('^')}</mover>": "hat(x)",
        }
        for page, line in cases.items():
            self.assertEqual(self.read(f"<p>One law of nature says that <math>{page}</math>, always.</p>"), [f"One law of nature says that {line}, always."])

    def test_what_the_letters_stand_for_stays_with_the_equation(self):
        out = self.read("<p>The force of a spring is <math><mi>F</mi><mo>=</mo><mi>k</mi><mi>x</mi></math> where:</p><ul><li>k, stiffness (N/m)</li><li>x, length (m)</li></ul><p>Springs were studied by many people over the years.</p>")
        self.assertEqual(out, ["The force of a spring is F = kx where: k, stiffness (N/m); x, length (m)", "Springs were studied by many people over the years."])

    def test_an_entry_keeps_the_name_it_belongs_to(self):
        """The page of an engine lists each variant and below it its power. The names were thrown away for being short, and nobody could tell any more which engine had 550 horsepower."""
        self.assertEqual(self.read("<h2>Variants</h2><dl><dt>R-1340-23</dt><dd>575 hp (429 kW)</dd><dt>R-1340-30</dt><dd>550 hp (410 kW)</dd></dl><h2>Winners</h2><ul><li>1986 – Leslie Lamport</li><li>1987 – Gordon Plotkin</li></ul>"),
                         ["[Variants] R-1340-23: 575 hp (429 kW); R-1340-30: 550 hp (410 kW)", "[Winners] 1986 – Leslie Lamport; 1987 – Gordon Plotkin"])
        self.assertEqual(self.read("<dl><dt>R-1340-30</dt><dd>550 hp (410 kW)</dd></dl><ul><li>Used in the Texan</li></ul>"), ["R-1340-30: 550 hp (410 kW); Used in the Texan"])
        self.assertEqual(self.read("<dl><dt>Songs</dt></dl><ul><li>The River</li><li>Home</li></ul><p>They were recorded in one night of the year 1990.</p>"), ["Songs: The River; Songs: Home", "They were recorded in one night of the year 1990."])
        self.assertEqual(len(self.read("<ul>" + "".join(f"<li>{1900 + k} – Winner number {k}</li>" for k in range(40)) + "</ul>")), 4)

    def test_powers_outside_formulas_stay_and_marks_of_footnotes_go(self):
        self.assertEqual(self.read('<p>It is 5.67 × 10<sup>−8</sup> in these units.<sup class="mw-ref reference">[3]</sup></p>'), ["It is 5.67 × 10^−8 in these units."])

    def test_paragraphs_that_write_out_an_equation_come_first_when_one_is_wanted(self):
        words = ["Springs are made of steel and the law of springs is old.", "The law of springs was found by Robert Hooke, who wrote of springs and the law.", "In numbers the law of springs is F = 3 x for the weak ones that people use at home."]
        self.assertNotIn("F = 3 x", Q.best(words, "law of springs", 80))
        self.assertIn("F = 3 x", Q.best(words, "law of springs", 80, stated=True))


class Speaking(unittest.TestCase):
    """The connection to the language model."""

    def test_a_reply_is_read_even_with_words_around_it(self):
        self.assertEqual(M.loads('Here it is: {"a": [1, 2]} as asked.'), {"a": [1, 2]})
        with self.assertRaises(M.Silent):
            M.loads("nothing")

    def test_it_can_be_switched_off(self):
        with patch.dict(os.environ, {"EIC_MODEL_URL": "none"}):
            self.assertIsNone(M.found())

    def test_a_model_says_how_much_it_takes_in_at_once_and_is_seen_reading(self):
        """A study of 12,000 word parts fits into one talk with the model on this machine, and a report of 36,000 does not. Nobody had asked. Reading the report was planned as if it took 87 seconds, and it took 1,131."""
        import json
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

        class Server(BaseHTTPRequestHandler):
            def reply(self, kind, body):
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self.reply("application/json", json.dumps({"data": [{"id": "small"}]} if self.path.endswith("/models") else {"total_slots": 2, "default_generation_settings": {"n_ctx": 16384}}).encode())

            def do_POST(self):
                asked = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path.endswith("/tokenize"):
                    return self.reply("application/json", json.dumps({"tokens": list(range(len(asked["content"].split())))}).encode())
                said = [{"choices": [{"delta": {"content": "Read."}}]}, {"choices": [{"delta": {}, "finish_reason": "stop"}], "timings": {"prompt_n": 6000, "prompt_ms": 100000.0}}]
                self.reply("text/event-stream", "".join(f"data: {json.dumps(piece)}\n\n" for piece in said).encode() + b"data: [DONE]\n\n")

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        model = M.reach(f"http://127.0.0.1:{server.server_port}/v1")
        self.assertEqual((model.holds, model.desk(), model.parts("one two three four"), model.reads()), (16384, 16384 - M.ROOM, 4, M.READS))             # as its server says and counts, and a first guess of how fast it reads
        model.say("Read this.")
        self.assertEqual(round(model.reads(), 1), round((6000 + 10 * M.READS) / 110, 1))         # 6,000 word parts in 100 seconds, as its server timed it
        far = M.Model("https://models.example/v1", "far")
        self.assertEqual((far.holds, far.desk(), far.parts("abc" * 100), M.ROOM >= 3 * 1800 + 600), (M.HOLDS, M.HOLDS - M.ROOM, 101, True))           # a model that does not say is taken to hold little, and its word parts are reckoned from the letters

    def test_an_empty_reply_is_asked_for_once_more_and_what_it_held_likely_is_kept(self):
        """An empty reply had thrown away a whole piece of work."""
        import json
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        asked = []
        REPLIES = [[{"delta": {"reasoning_content": "That is it."}}], [{"delta": {"content": "Here it is."}}],
                   [{"delta": {"content": x}, "logprobs": {"content": [{"token": x, "logprob": at}]}} for x, at in (('{"right": "', 0.0), ("yes", -0.5), ('"}', 0.0))], []]

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                for choice in REPLIES[min(len(asked), len(REPLIES)) - 1]:
                    self.wfile.write(f"data: {json.dumps({'choices': [choice]})}\n\n".encode())
                self.wfile.write(b"data: [DONE]\n\n")

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        model = M.Model(f"http://127.0.0.1:{server.server_port}/v1")
        self.assertEqual(model.say("Say where it is.", think=50), "Here it is.")
        self.assertEqual([x["chat_template_kwargs"]["enable_thinking"] for x in asked], [True, False])
        shape = {"type": "object", "properties": {"right": {"type": "string"}}, "required": ["right"]}
        reply = model.say("Is it right?", shape, odds=("right",))
        self.assertEqual((reply["right"], round(reply["odds"]["right"], 2)), ("yes", 0.61))
        with self.assertRaises(M.Silent):
            model.say("Say something.")
        self.assertEqual(len(asked), 4)             # without any thought before it, nothing is gained by asking again
        REPLIES[-1].append({"delta": {"content": "x = 1"}})
        self.assertEqual(model.say("Write a program.", begin="```python\n"), "```python\nx = 1")                 # it goes on from what it seems to have written already
        self.assertEqual(asked[-1]["messages"], [{"role": "user", "content": "Write a program."}, {"role": "assistant", "content": "```python\n"}])
        REPLIES[-1][:] = [{"delta": {"content": x}, "logprobs": {"content": [{"token": x, "logprob": at}]}} for x, at in (("It was ", 0.0), ("Lin", -1.6), ("d", 0.0), (".", 0.0))]
        told = model.say("Who was it?", odds=True)                      # with a text, every word part comes back with its chance
        self.assertEqual((told, asked[-1]["logprobs"], [x for x, _ in told.pieces]), ("It was Lind.", True, ["It was ", "Lin", "d", "."]))
        self.assertAlmostEqual(M.firmness(told.pieces, "Lind"), 0.2, 2)

    def test_what_goes_on_is_written_where_it_is_held(self):
        """The model's server keeps in each of its slots what it read and wrote there last. A first answer that was cut off was asked for its conclusion in the other slot, where everything was read anew, and that took
        26 seconds too long."""
        import json
        import threading
        import time
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        asked, waits = [], threading.Event()

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                asked.append(body)
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                goes_on, slow = body["messages"][-1]["role"] == "assistant", body["messages"][0]["content"].startswith("Slowly")
                try:
                    for word in ([" and so on."] if goes_on else ["One ", "two ", "three ", "four "] * 5 if slow else ["Fine."]):
                        self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {'content': word}}]})}\n\n".encode())
                        self.wfile.flush()
                        time.sleep(0.05 if slow and not goes_on else 0)
                    self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {}, 'finish_reason': 'stop'}]})}\n\ndata: [DONE]\n\n".encode())
                except OSError:
                    pass

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        model = M.Model(f"http://127.0.0.1:{server.server_port}/v1")
        slot = lambda: asked[-1]["id_slot"]
        first = model.say("What is the capital of France?")
        a = slot()
        self.assertEqual((str(first), first.seat), ("Fine.", a))
        model.say("Name a river in Spain.")
        b = slot()
        self.assertNotEqual(a, b)                   # another talk goes where nothing has been written for longer, and so the first one stays where it is
        self.assertEqual((model.say("What is the capital of France?", begin="Fine. So, in a word:"), slot()), ("Fine. So, in a word: and so on.", a))         # what goes on from the first talk is written where that talk is held,
        self.assertEqual((model.say([{"role": "user", "content": "What is the capital of France?"}, {"role": "assistant", "content": "Fine."}, {"role": "user", "content": "And of Spain?"}]), slot()), ("Fine.", a))    # however it goes on
        model.say("Something else altogether.")
        self.assertEqual(slot(), b)
        waits.set()
        held = []
        writer = threading.Thread(target=lambda: held.append(model.say("Slowly, please: count.", hold=waits.is_set)), daemon=True)
        writer.start()
        deadline = time.monotonic() + 5
        while not any(seat["kept"] for seat in model.seats) and time.monotonic() < deadline:
            time.sleep(0.01)
        kept = next(i for i, seat in enumerate(model.seats) if seat["kept"])
        for other in ("A third thing.", "A fourth thing."):         # by the time of the second, the slot of the reply that waits is the one in which nothing was written for the longest time. It is left alone all the same
            model.say(other)
            self.assertNotEqual(slot(), kept, other)
        waits.clear()
        writer.join(5)
        self.assertEqual((str(held[0]), slot(), model.seats[kept]["kept"]), ("One  and so on.", kept, False))          # and it goes on where it waited, from the word at which it stopped
        model.local = False
        model.say("Elsewhere.")
        self.assertNotIn("id_slot", asked[-1])      # a server elsewhere is told nothing of slots

    def test_a_long_read_waits_for_whoever_is_writing_and_nobody_is_sent_in_during_it(self):
        """The model's server reads and writes with one machine. A reply of 150 word parts took 11 seconds by itself and 152 beside a text of 5,000 that was being read for another reply: not a word of it came
        until the reading was over. An understanding once took 469 seconds because a report was being read beside it."""
        import json
        import threading
        import time
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        names = ("writer", "gone", "long", "short", "medium", "second", "again", "far")
        came, read, over = [], {n: threading.Event() for n in names}, {n: threading.Event() for n in names}      # the talks in the order in which they reached the server, and what ends each one's reading and its writing

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                name = body["messages"][-1]["content"].split(":")[0]
                came.append(name)
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                try:
                    read[name].wait(20)
                    self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {'content': name}}]})}\n\n".encode())
                    self.wfile.flush()
                    over[name].wait(20)
                    self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {}, 'finish_reason': 'stop'}]})}\n\ndata: [DONE]\n\n".encode())
                except OSError:
                    pass

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.addCleanup(lambda: [e.set() for e in (*read.values(), *over.values())])
        model, said, long = M.Model(f"http://127.0.0.1:{server.server_port}/v1"), {}, "word " * 2400          # 4,000 word parts: 80 seconds of reading at the first guess

        def say(name, words="", stop=None, more=()):
            def run():
                try:
                    said[name] = str(model.say([*more, {"role": "user", "content": f"{name}: {words}"}], stop=stop))
                except M.Cut:
                    said[name] = "cut"
            thread = threading.Thread(target=run, daemon=True)
            thread.start()
            return thread

        def reaches(name, within):
            """Does this talk reach the server within so many seconds?"""
            deadline = time.monotonic() + within
            while name not in came and time.monotonic() < deadline:
                time.sleep(0.01)
            return name in came

        def writes(name):
            """Its reading is over, and its first word has come."""
            read[name].set()
            deadline = time.monotonic() + 5
            while said.get(name) is None and len(model.writing) + len(said) < writes.seen + 1 and time.monotonic() < deadline:
                time.sleep(0.01)
            writes.seen += 1
        writes.seen = 0
        say("writer")
        self.assertTrue(reaches("writer", 5))
        writes("writer")
        stop = threading.Event()
        gone = say("gone", long, stop)
        self.assertFalse(reaches("gone", 0.3))              # somebody is writing, and this would take the machine from them for longer than they need to finish
        stop.set()
        gone.join(5)
        self.assertEqual((said.get("gone"), "gone" in came, any("gone" in seat["text"] for seat in model.seats)), ("cut", False, False))          # whoever is no longer needed leaves the line, and no slot is taken to hold what was never sent
        say("long", long)
        self.assertFalse(reaches("long", 0.3))
        over["writer"].set()
        self.assertTrue(reaches("long", 5))                 # the one on the table has finished, and the long one begins
        say("short")
        self.assertFalse(reaches("short", 0.3))             # nobody is sent in while the server reads: not a word would come until that is over
        writes("long")
        self.assertTrue(reaches("short", 5))
        writes("short")
        over["short"].set()
        say("medium", "word " * 40)                         # about a second of reading at the first guess
        self.assertFalse(reaches("medium", 0.3))            # it waits for the one that is writing,
        self.assertTrue(reaches("medium", 5))               # but no longer than it takes itself: the long one is still writing
        self.assertIsNone(said.get("long"))
        writes("medium")
        for name in ("medium", "long"):                     # the long one ends last, so the next talk goes to the other slot and the long one stays where it is held
            over[name].set()
            deadline = time.monotonic() + 5
            while said.get(name) is None and time.monotonic() < deadline:
                time.sleep(0.01)
        say("second")
        self.assertTrue(reaches("second", 5))
        writes("second")
        say("again", "and then?", more=[{"role": "user", "content": f"long: {long}"}, {"role": "assistant", "content": "long"}])
        self.assertTrue(reaches("again", 5))                # what a slot holds already is not read again, so nobody is waited for on its account
        self.assertIsNone(said.get("second"))
        writes("again")
        over["again"].set()
        model.local = False
        say("far", long)
        self.assertTrue(reaches("far", 5))                  # a server elsewhere has machines of its own
        self.assertIsNone(said.get("second"))

    def test_what_the_model_calls_comes_back_with_its_words(self):
        """The model's server hands on a call in pieces: its name first, then what it is given, bit by bit. The reply is over with its first call, as whatever follows was written before anybody saw what the call brings."""
        import json
        import threading
        import time
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        asked, sent = [], []
        call = lambda index, **function: {"tool_calls": [{"index": index, "function": function}]}
        replies = [[{"content": "I look "}, {"content": "first."}, call(0, name="bash", arguments=""), call(0, arguments='{"comm'), call(0, arguments='and": "ls -la"}'), call(1, name="bash", arguments='{"command": "rm x"}'), *[{"content": "and on "}] * 300],
                   [call(0, name="bash", arguments='{"command": "cat > a.py <<')],
                   [{"content": "It is all done."}]]

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                try:
                    for delta in replies[min(len(asked), len(replies)) - 1]:
                        self.wfile.write(f"data: {json.dumps({'choices': [{'delta': delta}]})}\n\n".encode())
                        self.wfile.flush()
                        sent.append(delta)
                        time.sleep(0.01)
                    self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {}, 'finish_reason': 'stop'}]})}\n\ndata: {json.dumps({'choices': [], 'usage': {'completion_tokens': 7}})}\n\ndata: [DONE]\n\n".encode())
                except OSError:
                    pass

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        model, hand = M.Model(f"http://127.0.0.1:{server.server_port}/v1"), [{"type": "function", "function": {"name": "bash", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}}}}]
        said = model.say("Look.", tools=hand)
        self.assertEqual((str(said), said.calls, asked[0]["tools"]), ("I look first.", [{"name": "bash", "arguments": {"command": "ls -la"}}], hand))
        self.assertLess(len(sent), 20)              # it was over with its first call, and nobody waited for what followed
        said = model.say("Write.", tools=hand)
        self.assertEqual((str(said), said.calls), ("", [{"name": "bash", "arguments": None}]))         # a call that broke off cannot be read, and is told as that. A reply that calls and says nothing is a reply all the same
        said, written = model.say("Done?", tools=hand), model.spent["written"]
        self.assertEqual((str(said), list(said.calls)), ("It is all done.", []))
        self.assertEqual((model.say("Done?"), "tools" in asked[-1], model.spent["written"] - written), ("It is all done.", False, 7))          # whoever is offered nothing is told of no tools, and a reply that ends by itself is read to its end, where the server says how much was written

    def test_words_arrive_and_can_be_cut_off(self):
        import json
        import threading
        import time
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        asked = []
        CODE = [*({"reasoning_content": x} for x in ("I could write\n```", "python\nx = 1\n", "```\n", "but no.")), "```python\ny = 2", "\n`", "``\n", *["and on "] * 400]

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                try:
                    for word in ["Hello", " world"] if len(asked) == 1 else CODE if len(asked) == 2 else ["on and on "] * 400:
                        self.wfile.write(f"data: {json.dumps({'choices': [{'delta': word if isinstance(word, dict) else {'content': word}}]})}\n\n".encode())
                        self.wfile.flush()
                        time.sleep(0.01)
                    self.wfile.write(b"data: [DONE]\n\n")
                except OSError:
                    pass

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        model = M.Model(f"http://127.0.0.1:{server.server_port}/v1")
        self.assertEqual(model.say("Say hello.", think=50), "Hello world")
        self.assertEqual((asked[0]["reasoning_budget_tokens"], asked[0]["chat_template_kwargs"]), (50, {"enable_thinking": True}))
        began = time.monotonic()
        self.assertEqual(model.say("Write a program.", think=50, until="\n```\n"), "```python\ny = 2")        # what it noted down while it was thinking has not ended the reply
        self.assertEqual((time.monotonic() - began < 2, "stop" in asked[1], model.spent["written"]), (True, False, 9))
        stop, began = threading.Event(), time.monotonic()
        threading.Timer(0.2, stop.set).start()
        with self.assertRaises(M.Cut):
            model.say("Go on for ever.", stop=stop)
        said = model.say("Go on until it is time.", due=time.time() + 0.3)          # what was said by then is kept
        self.assertEqual((said.cut, said[:17]), (True, "on and on on and "))
        self.assertLess(time.monotonic() - began, 2)
        busy, began = [False] * 5 + [True] * 4, time.monotonic()        # somebody else needs the machine more for a while
        said = model.say("Go on, but give way.", most=900, due=time.time() + 1.5, hold=lambda: bool(busy) and busy.pop(0))
        self.assertEqual((len(asked) - 5, asked[-1]["messages"][-1]["role"], said.startswith(asked[-1]["messages"][-1]["content"]), 890 < asked[-1]["max_tokens"] < 900, said.cut, model.speaking), (1, "assistant", True, True, True, set()))
        self.assertGreater(len(said), 2 * len(asked[-1]["messages"][-1]["content"]))
        stop, began = threading.Event(), time.monotonic()
        model.say("Say hello.", stop=stop)
        self.assertTrue(began < model.begun[stop] < time.monotonic())             # when its first word came


if __name__ == "__main__":
    unittest.main()
