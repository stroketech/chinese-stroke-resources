import copy
import json
import unittest
from pathlib import Path
from html.parser import HTMLParser
import benefits_page as page
import build

class Audit(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.anchors=[]
        self.ids=[]
        self.interactive=[]
        self.feed(content)
    def handle_starttag(self, tag, pairs):
        a=dict(pairs)
        if a.get('id'):
            self.ids.append(a['id'])
        if tag=='a':
            self.anchors.append(a['href'])
        if tag=='script' and a=={'defer':None,'src':'/assets/benefit-clock.js'}:
            return
        if tag=='form' or (tag=='script' and (a.get('type')!='application/ld+json' or 'src' in a)):
            self.interactive.append(tag)

class BenefitsPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        cls.catalog={r['id']:r for r in json.loads((build.ROOT/'catalog/sources.json').read_text())}
        cls.data=json.loads((build.ROOT/'guides/benefits/caregiver-survivor-routes.json').read_text())
    def test_bilingual_routes_emergency_and_source_links_without_forms(self):
        for lang,prefix in [('zh',''),('en','en/')]:
            h=(build.OUT/prefix/'benefits/index.html').read_text()
            a=Audit(h)
            self.assertIn('tel:120',a.anchors)
            self.assertEqual([],a.interactive)
            self.assertEqual(len(set(a.ids)),len(a.ids))
            self.assertTrue({v[1:] for v in a.anchors if v.startswith('#')}<=set(a.ids))
            self.assertIn(f'<link rel="canonical" href="https://china.stroke.tools/{prefix}benefits/">',h)
            self.assertIn(f'https://china.stroke.tools/{prefix}benefits/',(build.OUT/'sitemap.xml').read_text())
            for r in self.data['routes']:
                self.assertIn(r['id'],a.ids)
                self.assertIn(r['recipient'][lang],h)
                for k in r['sources']:
                    self.assertIn(self.catalog[k]['url'],a.anchors)
            for route in ('index.html','categories/benefits/index.html'):
                self.assertIn(f'href="/{prefix}benefits/"',(build.OUT/prefix/route).read_text())
    def test_docs_and_export_are_consistent_and_payees_not_conflated(self):
        public=json.loads((build.OUT/'data/stroke-benefits.json').read_text())
        self.assertEqual(self.data['routes'],public['routes'])
        self.assertEqual(set(public['sources']),{key for r in self.data['routes'] for key in r['sources']})
        self.assertEqual(page.markdown(self.data,self.catalog),(build.ROOT/'guides/benefits/caregiver-survivor-routes.md').read_text())
        rows={r['id']:r for r in self.data['routes']}
        self.assertEqual('dated',rows['tianjin-family-payment']['status'])
        self.assertEqual('dated',rows['jingjiang-family-payment']['status'])
        self.assertIn('insured person',rows['jingjiang-family-payment']['recipient']['en'])
        self.assertIn('caregiver',rows['tianjin-family-payment']['recipient']['en'])
    def test_unknown_sources_and_missing_translations_fail(self):
        for corrupt in [lambda d:d['routes'][0]['sources'].append('invalid'),lambda d:d['routes'][0]['recipient'].pop('en')]:
            x=copy.deepcopy(self.data)
            corrupt(x)
            with self.assertRaises(ValueError):
                page.validate(x,self.catalog)
