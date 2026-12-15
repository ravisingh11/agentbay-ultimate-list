import unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class SourceReview(unittest.TestCase):
 def test_exclusion_can_be_reapplied_without_losing_earlier_licence_correction(self):
  import sys
  sys.path.insert(0,str(ROOT/'scripts'));import catalog
  row=dict(json.loads((ROOT/'catalog.json').read_text())[0]);row['id']='retired-example'
  evidence=[{'url':'https://github.com/example/public','checked_at':'2026-12-14','note':'Public source no longer available; prior licence warning retained.'}]
  correction={'id':row['id'],'fields':{'license_scope':'Existing licence warning remains.'},'evidence':evidence}
  policy={'schema_version':1,'additions':[],'corrections':[correction],'exclusions':[{'id':row['id'],'reason':'Verified source is unavailable; preserve its reviewed warning.','evidence':evidence}]}
  once=catalog.apply_curation([row],policy);self.assertEqual(once,[]);self.assertEqual(catalog.apply_curation(once,policy),[]);self.assertEqual(policy['corrections'],[correction])
 def test_unavailable_sources_are_excluded_with_visible_reasons(self):
  review=json.loads((ROOT/'data/source-review-2026-12-14.json').read_text())['records'];active={r['id'] for r in json.loads((ROOT/'catalog.json').read_text())};exclusions={r['id']:r for r in json.loads((ROOT/'data/curation.json').read_text())['exclusions']};page=(ROOT/'skills/disabled.md').read_text()
  rows=[r for r in review if r['decision']=='excluded'];self.assertEqual(len(rows),36)
  for row in rows:
   self.assertNotIn(row['id'],active);self.assertEqual(exclusions[row['id']]['reason'],row['reason']);self.assertIn(row['reason'],page)
  self.assertGreaterEqual(page.count('**Disabled**'),38)
 def test_repairs_preserve_identity_and_original_instruction_blob(self):
  active={r['id']:r for r in json.loads((ROOT/'catalog.json').read_text())};review=json.loads((ROOT/'data/source-review-2026-12-14.json').read_text())['records'];rows=[r for r in review if r['decision']=='source_repaired'];self.assertEqual(len(rows),4)
  for row in rows:
   self.assertEqual(active[row['id']]['website_url'],row['source']);self.assertRegex(row['blob'],r'^[a-f0-9]{40}$');self.assertNotEqual(row['source'],row['previous_source'])
