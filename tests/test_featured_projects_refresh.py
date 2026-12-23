"""Offline regression checks for the targeted Featured Projects refresh."""
from __future__ import annotations
import json
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_featured_projects import expected_files, START, END

NS="{http://www.w3.org/2000/svg}"


class FeaturedProjectsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=json.loads((ROOT/"content/projects.json").read_text())
        cls.projects=cls.config["flagship"]
        cls.outputs=expected_files(ROOT)

    def test_project_order_names_and_numbers(self):
        self.assertEqual([(p["slug"],p["number"]) for p in self.projects],
                         [("portfolio","01"),("vigilant","02"),("orchestrix","03"),("contractgraph","04")])
        self.assertEqual(self.projects[2]["name"],"Orchestrix")

    def test_links_and_labels(self):
        self.assertEqual([p["url"] for p in self.projects], [
            "https://nareshba.dev",
            "https://github.com/Phoenixarjun/VIGILANT",
            "https://github.com/Phoenixarjun/orchestrix",
            "https://github.com/Phoenixarjun/ContractGraph"])
        self.assertEqual(self.projects[0]["cta_label"],"Visit Portfolio ↗")
        self.assertEqual(self.outputs["README.md"].count("https://nareshba.dev"),1)

    def test_required_languages_and_frameworks(self):
        self.assertTrue({"TypeScript","Next.js","Fastify"} <= set(self.projects[0]["technologies"]))
        self.assertTrue({"Java","Spring Boot","Go","Python","FastAPI","ONNX"} <= set(self.projects[1]["technologies"]))
        self.assertTrue({"Java","Spring Boot","Go","Python","FastAPI","Redpanda"} <= set(self.projects[2]["technologies"]))

    def test_new_assets_are_deterministic(self):
        for rel,expected in self.outputs.items():
            self.assertEqual((ROOT/rel).read_text(),expected,rel)

    def test_card_dimensions_and_number(self):
        for pr in self.projects:
            for suffix in ("","-light"):
                rel=f"assets/projects/{pr['slug']}{suffix}.svg"
                root=ET.fromstring(self.outputs[rel])
                self.assertEqual(root.attrib["viewBox"],"0 0 1160 216")
                nums=[el.text for el in root.findall(NS+"text") if el.attrib.get("x")=="65"]
                self.assertEqual(nums,[pr["number"]])
                self.assertEqual(self.outputs[rel],self.outputs[f"assets/projects/featured/{pr['slug']}{suffix}.svg"])

    def test_svg_self_contained_and_valid_refs(self):
        for rel,raw in self.outputs.items():
            if not rel.endswith(".svg"): continue
            root=ET.fromstring(raw)
            ids=[el.attrib["id"] for el in root.iter() if "id" in el.attrib]
            self.assertEqual(len(ids),len(set(ids)),rel)
            refs=set(re.findall(r"url\(#([^)]*)\)",raw))
            self.assertTrue(refs <= set(ids),(rel,refs-set(ids)))
            for el in root.iter():
                self.assertNotIn(el.tag.split("}")[-1],{"script","foreignObject","image"},rel)
                for key,val in el.attrib.items():
                    self.assertFalse(key.lower().startswith("on"),rel)
                    if key.endswith("href"): self.assertTrue(val.startswith("#"),rel)

    def test_standalone_diagrams(self):
        for pr in self.projects:
            for suffix in ("","-light"):
                rel=pr["visual"].replace(".svg",suffix+".svg")
                root=ET.fromstring(self.outputs[rel])
                self.assertEqual(root.attrib["viewBox"],"0 0 348 168",rel)

    def test_readme_has_one_link_per_card_with_light_dark_images(self):
        section=self.outputs["README.md"].split(START,1)[1].split(END,1)[0]
        for pr in self.projects:
            self.assertEqual(section.count(f'href="{pr["url"]}"'),1)
            self.assertIn(f'./assets/projects/{pr["slug"]}.svg',section)
            self.assertIn(f'./assets/projects/{pr["slug"]}-light.svg',section)
        for old in ("architecture-as-memory.svg","promptnova.svg","credflow.svg"):
            self.assertNotIn(old,section)


if __name__=="__main__":
    unittest.main(verbosity=2)
