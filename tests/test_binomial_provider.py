import copy,importlib.util,json,pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
catalog=load('binomial_catalog','scripts/catalog.py');finder=load('binomial_finder','scripts/finder_candidates.py')
class BinomialProviderTests(unittest.TestCase):
 def test_exact_repository_attribution_preserves_other_projects(self):
  self.assertEqual(catalog.preferred_provider('https://github.com/RaviSingh11/Binomial'),'Binomial')
  for repo in ['ravisingh11/agentbay-ultimate-list','ravisingh11/binomial-fork','someone/binomial']:
   self.assertNotEqual(catalog.preferred_provider('https://github.com/'+repo),'Binomial')
  self.assertEqual(catalog.preferred_provider('https://github.com/microsoft/autogen'),'Microsoft')
 def test_registry_rejects_unsafe_empty_and_duplicate_scopes(self):
  provider=next(p for p in catalog.PREFERRED_PROVIDERS['providers']if p['name']=='Binomial')
  catalog.validate_policy({'providers':[provider]})
  for repos in [[],['ravisingh11/*'],['RaviSingh11/binomial'],['https://github.com/ravisingh11/binomial'],['ravisingh11/binomial']*2,'ravisingh11/binomial']:
   with self.subTest(repos=repos),self.assertRaises(ValueError):catalog.validate_policy({'providers':[{**provider,'github_repositories':repos}]})
 def test_low_star_source_is_scoped_without_promoting_other_repositories(self):
  row={'repository':'ravisingh11/binomial','path':'skills/binomial-code-review/SKILL.md','name':'binomial-code-review','commit':'a'*40,'blob':'b'*40}
  meta={'stargazers_count':0,'forks_count':0,'license':{'spdx_id':'MIT'}}
  curation={'additions':[],'corrections':[],'exclusions':[]}
  added,_=finder.propose({'skills':[row],'repositories':{}},[],curation,catalog.PREFERRED_PROVIDERS,verify=lambda _:meta)
  self.assertEqual(len(added),1)
  added,_=finder.propose({'skills':[{**row,'repository':'ravisingh11/unrelated'}],'repositories':{}},[],curation,catalog.PREFERRED_PROVIDERS,verify=lambda _:meta)
  self.assertEqual(added,[])
 def test_curated_skills_match_reviewed_sources_and_mit_notices(self):
  review=json.loads((ROOT/'data/binomial-source-refresh-2026-12-06.json').read_text())
  expected={'https://github.com/'+review['repository']+'/blob/'+review['revision']+'/'+f['path'] for f in review['tree'] if f['path'].endswith('/SKILL.md')}
  rows=json.loads((ROOT/'skills/catalog.json').read_text());rows=[r for r in rows if r['repository_url']=='https://github.com/'+review['repository']]
  self.assertTrue(expected);self.assertEqual(len(rows),len(expected));self.assertEqual({r['website_url']for r in rows},expected)
  self.assertEqual(len({r['id']for r in rows}),len(rows))
  for r in rows:
   self.assertEqual(r['preferred_provider'],'Binomial');self.assertEqual(r['license'],'MIT');self.assertFalse(r['recommended'])
if __name__=='__main__':unittest.main()
