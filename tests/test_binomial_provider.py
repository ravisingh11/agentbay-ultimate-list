import copy,importlib.util,json,pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
catalog=load('binomial_catalog','scripts/catalog.py');finder=load('binomial_finder','scripts/finder_candidates.py')
class BinomialProviderTests(unittest.TestCase):
 def test_exact_repository_attribution_preserves_other_projects(self):
  self.assertEqual(catalog.preferred_provider('https://github.com/RaviSingh11/Binomial'),'')
  self.assertEqual(catalog.preferred_provider('https://github.com/ravisingh11/elevate'),'Elevate')
  for repo in ['ravisingh11/agentbay-ultimate-list','ravisingh11/binomial-fork','someone/binomial']:
   self.assertNotEqual(catalog.preferred_provider('https://github.com/'+repo),'Elevate')
  self.assertEqual(catalog.preferred_provider('https://github.com/microsoft/autogen'),'Microsoft')
 def test_registry_rejects_unsafe_empty_and_duplicate_scopes(self):
  provider=next(p for p in catalog.PREFERRED_PROVIDERS['providers']if p['name']=='Elevate')
  catalog.validate_policy({'providers':[provider]})
  for repos in [[],['ravisingh11/*'],['RaviSingh11/binomial'],['https://github.com/ravisingh11/binomial'],['ravisingh11/binomial']*2,'ravisingh11/binomial']:
   with self.subTest(repos=repos),self.assertRaises(ValueError):catalog.validate_policy({'providers':[{**provider,'github_repositories':repos}]})
 def test_low_star_source_is_scoped_without_promoting_other_repositories(self):
  row={'repository':'ravisingh11/elevate','path':'skills/elevate-code-review/SKILL.md','name':'elevate-code-review','commit':'a'*40,'blob':'b'*40}
  meta={'stargazers_count':0,'forks_count':0,'license':{'spdx_id':'MIT'}}
  curation={'additions':[],'corrections':[],'exclusions':[]}
  added,_=finder.propose({'skills':[row],'repositories':{}},[],curation,catalog.PREFERRED_PROVIDERS,verify=lambda _:meta)
  self.assertEqual(len(added),1)
  added,_=finder.propose({'skills':[{**row,'repository':'ravisingh11/unrelated'}],'repositories':{}},[],curation,catalog.PREFERRED_PROVIDERS,verify=lambda _:meta)
  self.assertEqual(added,[])
 def test_smart_testing_is_listed_with_approved_identity_and_pin(self):
  rows=json.loads((ROOT/'skills/catalog.json').read_text())
  row=next(r for r in rows if r['name']=='elevate-smart-testing')
  self.assertEqual(row['id'],'community:a53d2142-ab91-5e6f-bc61-4a8cebaa2904')
  self.assertEqual(row['website_url'],'https://github.com/ravisingh11/elevate/blob/a35c1793a8ae8e630c2a98a07c6bc15ecaf4525b/skills/elevate-smart-testing/SKILL.md')
  self.assertEqual(row['license'],'MIT')
 def test_curated_skills_match_reviewed_sources_and_mit_notices(self):
  review=json.loads((ROOT/'data/elevate-source-migration-2026-12-15.json').read_text())
  expected={'https://github.com/'+review['repository']+'/blob/'+review['revision']+'/'+f['path'] for f in review['skills']}
  rows=json.loads((ROOT/'skills/catalog.json').read_text());rows=[r for r in rows if r['repository_url']=='https://github.com/'+review['repository']]
  self.assertEqual(len(expected),34);disabled=json.loads((ROOT/'data/disabled-skills.json').read_text())['skills'];blocked={r['path'] for r in disabled if r.get('decision')=='quality-disabled' and r['repository']==review['repository']}
  expected={url for url in expected if url.split('/blob/'+review['revision']+'/')[1] not in blocked}
  historical=[r for r in rows if r['website_url'] in expected]
  self.assertEqual(len(historical),32);self.assertEqual({r['website_url']for r in historical},expected)
  historical_by_id={r['id']:r for r in historical}
  for source in review['skills']:
   if source['path'] not in blocked:
    self.assertEqual(historical_by_id[source['id']]['name'],source['name'])
    self.assertEqual(historical_by_id[source['id']]['website_url'],'https://github.com/'+review['repository']+'/blob/'+review['revision']+'/'+source['path'])
  additions=json.loads((ROOT/'data/curation.json').read_text())['additions']
  newer=[a for a in additions if a['fields']['repository_url']=='https://github.com/'+review['repository']]
  self.assertEqual({r['id'] for r in rows},{r['id'] for r in historical}|{a['id'] for a in newer})
  for addition in newer:
   row=next(r for r in rows if r['id']==addition['id'])
   self.assertEqual(row['website_url'],addition['fields']['website_url'])
   self.assertEqual(row['name'],addition['fields']['name'])
   license_url=row['website_url'].removesuffix('SKILL.md')+'LICENSE'
   self.assertIn(license_url,{e['url'] for e in addition['evidence']})
  self.assertEqual(len({r['id']for r in rows}),len(rows))
  original_ids={
   'elevate-bug-hunter':'community:c96b6c88-c1d9-5e89-9310-a177dff09aca',
   'elevate-code-review':'community:53ae1dd6-21f6-5de9-9128-6a371a82ddc4',
   'elevate-commit-message-enforcer':'community:6a2c6056-cf8b-5893-9c50-e471d0e22720',
   'elevate-github-actions-hardening':'community:c6a37bb8-b0b4-5b15-837d-ca9d1773942f',
   'elevate-multi-tenant-readiness':'community:07378af9-b103-5439-a3df-7c163e54d6f5',
   'elevate-security-audit-lite':'community:055b71d5-2e14-5fa0-9892-1bfdae031d5d',
  }
  current_ids={r['name']:r['id'] for r in rows}
  self.assertEqual({name:current_ids[name] for name in original_ids},original_ids)
  paths={f['path'] for f in review['tree']}
  for r in rows:
   if r in historical:self.assertIn('skills/'+r['name']+'/LICENSE',paths)
   self.assertEqual(r['preferred_provider'],'Elevate');self.assertEqual(r['license'],'MIT');self.assertFalse(r['recommended'])
if __name__=='__main__':unittest.main()

class BinomialQualityExclusionTests(unittest.TestCase):
 def test_quality_exclusions_block_future_finder_proposals(self):
  curation=json.loads((ROOT/'data/curation.json').read_text())
  disabled=[r for r in json.loads((ROOT/'data/disabled-skills.json').read_text())['skills'] if r.get('decision')=='quality-disabled']
  self.assertEqual(len(disabled),4)
  rows=[{'repository':r['repository'],'path':r['path'],'name':r['name'],'commit':r['checked_commit'],'blob':r['old_blob']} for r in disabled]
  meta={'stargazers_count':0,'forks_count':0,'license':{'spdx_id':'MIT'}}
  added,_=finder.propose({'skills':rows,'repositories':{}},[],curation,catalog.PREFERRED_PROVIDERS,verify=lambda _:meta)
  self.assertEqual(added,[])
  markdown=(ROOT/'skills/README.md').read_text();disabled_page=(ROOT/'skills/disabled.md').read_text()
  for r in disabled:
   self.assertNotIn(r['name'],markdown);self.assertIn(r['name'],disabled_page);self.assertIn(r['reason'],disabled_page)
