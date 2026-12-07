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
 def test_six_unique_curated_skills_keep_pinned_sources_and_mit_notices(self):
  rows=json.loads((ROOT/'skills/catalog.json').read_text());rows=[r for r in rows if r['repository_url']=='https://github.com/ravisingh11/binomial']
  self.assertEqual(len(rows),6);self.assertEqual(len({r['website_url']for r in rows}),6)
  for r in rows:
   self.assertEqual(r['preferred_provider'],'Binomial');self.assertEqual(r['license'],'MIT');self.assertIn('/blob/84781b3c79a7b31637fd80c7e3b6c96323e5f754/',r['website_url']);self.assertFalse(r['recommended'])
if __name__=='__main__':unittest.main()
