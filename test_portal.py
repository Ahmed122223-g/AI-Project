"""Offline smoke tests. Run with python -B -m unittest test_portal."""
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from portal import app, GAMES, DIR


class AtlasTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)

    def run_lab(self,i,**body):
        response=self.client.post(f"/api/run/{i}",json=body)
        self.assertEqual(response.status_code,200,response.text[:180])
        return response.json()

    def test_launchers(self):
        for i,directory in DIR.items():
            if i==12:
                continue
            opened=[]
            with self.subTest(i=i), patch("sys.argv",["main.py"]), patch("runpy.run_path",return_value={"launch":opened.append}):
                with self.assertRaises(SystemExit):
                    run_path(str(directory/"main.py"),run_name="__main__")
                self.assertEqual(opened,[i])

    def test_library(self):
        entries=self.client.get("/api/projects").json()
        self.assertEqual([e["id"] for e in entries],list(range(1,34)))
        self.assertEqual(self.client.get("/api/lab").status_code,200)
        for project in entries:
            i=project["id"]
            with self.subTest(i=i):
                self.assertEqual(self.client.get(f"/lab/{i}/").status_code,200)
                if i==12:
                    continue
                result=self.run_lab(i)
                self.assertTrue(result["stats"])
                self.assertTrue(all(len(row)==len(result["columns"]) for row in result["rows"]))
                if "votes" in result:
                    self.assertEqual(sum(result["votes"].values()),result["stats"]["neighbors"])

    def test_games(self):
        for i in GAMES:
            with self.subTest(i=i):
                state=self.run_lab(i)
                bad=self.client.post(f"/api/run/{i}",json={"token":state["token"],"move":999})
                self.assertEqual(bad.status_code,422)
                original=state
                for turn in range(90):
                    if not state["legal"]:
                        break
                    state=self.run_lab(i,token=state["token"],move=state["legal"][0])
                    if i==30:
                        self.assertEqual(sum(state["board"]),48)
                self.assertFalse(state["legal"])
                self.assertIn(state["title"],["You won","Computer won","Draw"])
                replay=self.run_lab(i,token=original["token"],move=original["legal"][0])
                self.assertTrue(replay["rows"])

    def test_examples(self):
        self.assertEqual(self.run_lab(1)["stats"]["cost"],418)
        self.assertEqual(self.run_lab(2)["title"],self.run_lab(2,inputs={"algorithm":"Minimax"})["title"])
        self.assertEqual(self.run_lab(3)["stats"]["exceptions"],0)
        self.assertEqual(self.run_lab(3,inputs={"premise":"P | Q"})["stats"]["exceptions"],1)
        self.assertIn(4,self.run_lab(7)["frames"][-1][0])
        self.assertFalse(self.run_lab(7,inputs={"jug_a":6,"jug_b":4,"target":3})["frames"])
        self.assertEqual(self.run_lab(15,inputs={"custom_tiles":"1 2 3 4 5 6 7 0 8"})["stats"]["moves"],1)
        route=self.run_lab(21)
        self.assertEqual(route["stats"]["blocks"],len(route["frames"])-1)
        for algorithm in ["Genetic","Hill climbing"]:
            trip=self.run_lab(32,inputs={"budget":800,"hours":10,"algorithm":algorithm})
            self.assertLessEqual(sum(r[2] for r in trip["rows"]),800)
            self.assertLessEqual(sum(r[3] for r in trip["rows"]),10)

    def test_invalid_inputs(self):
        for i,fields in [(1,{"graph":"unknown"}),(3,{"premise":"("}),(5,{"neighbors":0}),
                         (15,{"custom_tiles":"8 7"}),(20,{"size":100}),(24,{"symptoms":["unknown"]})]:
            with self.subTest(i=i):
                self.assertEqual(self.client.post(f"/api/run/{i}",json={"inputs":fields}).status_code,422)


    def test_motion(self):
        room=self.run_lab(6)
        self.assertEqual(room["stats"]["remaining"],0)
        self.assertGreater(room["stats"]["charges"],0)
        for (a,_,before,_),(b,_,after,action) in zip(room["frames"],room["frames"][1:]):
            self.assertLessEqual(sum(abs(x-y) for x,y in zip(a,b)),1)
            self.assertGreaterEqual(after,0)
            if after>before:
                self.assertEqual(b,[0,0])
                self.assertEqual(action,"Charging")
        for algorithm in ("genetic","random_restart"):
            result=self.run_lab(20,inputs={"algorithm":algorithm})
            self.assertEqual(result["frames"][-1],result["queens"])
            self.assertEqual(len(result["frames"]),len(result["series"]))
        self.assertEqual(self.run_lab(28,inputs={"seed":3})["title"],"Escaped")
        self.assertLess(self.run_lab(28)["stats"]["turns"],60)

    def test_snake_continuation(self):
        chunk=self.run_lab(31)
        expected=0
        while True:
            for turn,head,food,score in chunk["rows"]:
                self.assertEqual(turn,expected)
                expected+=1
            if not chunk["more"]:
                break
            self.assertLess(expected,12**4)
            chunk=self.run_lab(31,token=chunk["more"])
        self.assertGreater(expected,400)
        self.assertEqual(chunk["title"],"Board filled")
        self.assertEqual(len(set(map(tuple,chunk["frames"][-1][0]))),144)

    def test_snake_trapped(self):
        chunk=self.run_lab(31,inputs={"strategy":"Safe A*","size":8})
        while chunk["more"]:
            chunk=self.run_lab(31,token=chunk["more"])
        snake,food=chunk["frames"][-1]
        self.assertIsNotNone(food)
        y,x=snake[0]
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            if 0<=y+a<8 and 0<=x+b<8:
                self.assertIn([y+a,x+b],snake[:-1])
