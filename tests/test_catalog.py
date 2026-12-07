"""Regressions for additive maintenance and export ownership; no network or skills execute."""
import csv
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1]/'scripts/catalog.py'
spec = importlib.util.spec_from_file_location('catalog', SCRIPT)
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)


def row(rid='one', **changes):
    value = {field: '' for field in catalog.FIELDS}
    value.update(id=rid, name='Example', type='Skill',
                 website_url='https://github.com/example/project/blob/main/skills/example/SKILL.md',
                 repository_url='https://github.com/example/project', categories=['Software development'],
                 tags=[], use_cases=[], repository_archived=False,
                 repository_status_checked_at=None, github_stars=None, github_stars_checked_at=None,
                 recommended=False, listing_scope='direct_list')
    value.update(changes)
    return catalog.summarize_catalog([value])[0][0]


def curation(**changes):
    return {'schema_version':1,'additions':[],'corrections':[],'exclusions':[],**changes}


def evidence():
    return [{'url':'https://github.com/example/project','checked_at':'2026-01-01',
             'note':'Verified the public component source and category.'}]


class MaintenanceTests(unittest.TestCase):
    def test_refresh_review_names_retained_records_and_resolves_aliases(self):
        before = [row('keep'), row('absent', name='Review this source')]
        incoming = [row('alias', name='Updated'), row('new')]
        merged, _ = catalog.augment(before, incoming, {'alias': 'keep'})
        report = catalog.refresh_review(before, incoming, merged, {'alias': 'keep'})
        self.assertEqual([r['id'] for r in report['new_upstream_records']], ['new'])
        self.assertEqual([r['id'] for r in report['changed_upstream_records']], ['keep'])
        self.assertEqual([r['id'] for r in report['retained_absent_records']], ['absent'])
        self.assertEqual(report['automatic_removals'], 0)

    def test_import_augments_and_retains_absent_records(self):
        baseline = [row(),row('local',name='Local',repository_url='https://github.com/example/local')]
        incoming = [row(name='Updated'),row('new',name='New')]
        actual, delta = catalog.augment(baseline,incoming,{})
        self.assertEqual({r['id'] for r in actual},{'one','local','new'})
        self.assertEqual(next(r for r in actual if r['id']=='one')['name'],'Updated')
        self.assertEqual(delta['retained_absent_ids'],1)
        self.assertEqual(delta['removed_automatically'],0)

    def test_correction_survives_later_upstream_update(self):
        source = curation(corrections=[{'id':'one','fields':{'categories':['Browser automation']},'evidence':evidence()}])
        curated = catalog.apply_curation([row()],source)
        imported, _ = catalog.augment(curated,[row(categories=['Research and search'])],{})
        self.assertEqual(catalog.apply_curation(imported,source)[0]['categories'],['Browser automation'])

    def test_local_addition_is_idempotent_and_does_not_invent_statistics(self):
        rid = 'community:12345678-1234-1234-1234-123456789abc'
        fields = {key:row()[key] for key in ('name','type','website_url','repository_url','categories','tags')}
        source = curation(additions=[{'id':rid,'fields':fields,'evidence':evidence()}])
        actual = catalog.apply_curation([],source)
        self.assertIsNone(actual[0]['github_stars'])
        self.assertEqual(actual[0]['agentbay_url'],'')
        self.assertEqual(catalog.apply_curation(actual,source),actual)

    def test_local_addition_adopted_upstream_keeps_source_link_and_stable_id(self):
        rid = 'community:12345678-1234-1234-1234-123456789abc'
        fields = {key:row()[key] for key in ('name','type','website_url','repository_url','categories','tags')}
        source = curation(additions=[{'id':rid,'fields':fields,'evidence':evidence()}])
        baseline = catalog.apply_curation([],source)
        imported = row('site-id',agentbay_url='https://agentbay.io/?project=site-id#catalog',github_stars=10,
                       github_stars_checked_at='2026-01-01T00:00:00Z')
        rows, aliases = catalog.normalize(baseline+[imported],preferred_ids={rid})
        self.assertEqual(aliases,{'site-id':rid})
        self.assertEqual(rows[0]['agentbay_url'],imported['agentbay_url'])
        rows = catalog.apply_curation(rows,source)
        self.assertEqual(rows[0]['agentbay_url'],imported['agentbay_url'])
        updated, _ = catalog.augment(rows,[imported],aliases)
        curated = catalog.apply_curation(updated,source)
        self.assertEqual(curated[0]['id'],rid)
        self.assertEqual(curated[0]['github_stars'],10)

    def test_generated_fields_cannot_be_overridden(self):
        for field in ('description','recommended','id','preferred_provider'):
            with self.subTest(field=field),self.assertRaises(ValueError):
                catalog.apply_curation([row()],curation(corrections=[{'id':'one','fields':{field:'invented'},'evidence':evidence()}]))

    def test_unknown_correction_and_unverified_addition_fail(self):
        with self.assertRaises(ValueError):
            catalog.apply_curation([row()],curation(corrections=[{'id':'missing','fields':{'name':'Changed'},'evidence':evidence()}]))
        with self.assertRaises(ValueError):
            catalog.apply_curation([],curation(additions=[{'id':'community:invalid','fields':{'name':'No evidence'},'evidence':[]}]))

    def test_duplicate_components_merge_metadata_and_keep_id_mapping(self):
        rows, aliases = catalog.normalize([row('a',tags=['Python']),row('b',categories=['Research and search'])])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['tags'],['Python'])
        self.assertEqual(rows[0]['categories'],['Software development','Research and search'])
        self.assertEqual(aliases,{'b':'a'})

    def test_distinct_component_paths_are_not_duplicates(self):
        other = row('b',website_url='https://github.com/example/project/blob/main/skills/other/SKILL.md')
        self.assertEqual(len(catalog.normalize([row(),other])[0]),2)

    def test_distinct_documentation_anchors_are_not_duplicates(self):
        one = row('a',website_url='https://example.com/skills#one')
        two = row('b',website_url='https://example.com/skills#two')
        self.assertEqual(len(catalog.normalize([one,two])[0]),2)

    def test_existing_retained_id_wins_over_new_duplicate(self):
        rows, aliases = catalog.normalize([row('existing'),row('aaa')],preferred_ids={'existing'})
        self.assertEqual(rows[0]['id'],'existing')
        self.assertEqual(aliases,{'aaa':'existing'})

    def test_upstream_duplicate_never_resurrects_old_id(self):
        existing = [row('retained')]
        incoming = [row('old',tags=['New tag']),row('retained')]
        actual, _ = catalog.augment(existing,incoming,{'old':'retained'})
        self.assertEqual([r['id'] for r in actual],['retained'])
        self.assertEqual(actual[0]['tags'],['New tag'])

    def test_exclusion_is_explicit_and_survives_import(self):
        source = curation(exclusions=[{'id':'one','reason':'Confirmed source is no longer public.','evidence':evidence()}])
        self.assertEqual(catalog.apply_curation([row()],source),[])

    def test_ownership_attribution_uses_registry_not_name(self):
        actual, _ = catalog.normalize([row(repository_url='https://github.com/microsoft/example')])
        self.assertEqual(actual[0]['preferred_provider'],'Microsoft')
        self.assertFalse(actual[0]['recommended'])
        text = catalog.listing_line(actual[0])
        self.assertIn('Microsoft · Official source',text)
        self.assertNotIn('Recommended',text)
        fork, _ = catalog.normalize([row(name='Microsoft example')])
        self.assertEqual(fork[0]['preferred_provider'],'')

    def test_repository_provider_scope_does_not_claim_personal_account(self):
        policy = {'providers': [{'name': 'Binomial', 'github_owners': [],
            'github_repositories': ['ravisingh11/binomial'], 'homepage_url': 'https://binomial.network'}]}
        catalog.validate_policy(policy)
        self.assertEqual(catalog.preferred_provider('https://github.com/RaviSingh11/Binomial.git', policy), 'Binomial')
        for repository in ('agentbay-ultimate-list', 'ai-software-toolkit', 'binomial-fork'):
            self.assertEqual(catalog.preferred_provider('https://github.com/ravisingh11/' + repository, policy), '')

    def test_exact_repository_provider_precedes_owner_scope(self):
        policy = {'providers': [
            {'name': 'Owner', 'github_owners': ['example'], 'homepage_url': 'https://example.com'},
            {'name': 'Component', 'github_owners': [], 'github_repositories': ['example/component'],
             'homepage_url': 'https://example.com/component'}]}
        catalog.validate_policy(policy)
        self.assertEqual(catalog.preferred_provider('https://github.com/example/component', policy), 'Component')
        self.assertEqual(catalog.preferred_provider('https://github.com/example/other', policy), 'Owner')

    def test_provider_registry_rejects_invalid_or_duplicate_scopes(self):
        provider = {'name': 'Scoped', 'github_owners': [], 'github_repositories': ['example/component'],
                    'homepage_url': 'https://example.com'}
        for repositories in ([], 'example/component', ['Example/component'], ['example/component/extra'],
                             ['https://github.com/example/component'], ['example/..'], ['example/.'],
                             ['example/component.git'], ['example/component', 'example/component'], [None]):
            with self.subTest(repositories=repositories), self.assertRaises(ValueError):
                catalog.validate_policy({'providers': [{**provider, 'github_repositories': repositories}]})
        for second in ({**provider, 'name': 'Other'}, {**provider, 'github_repositories': ['example/other']}):
            with self.subTest(second=second), self.assertRaises(ValueError):
                catalog.validate_policy({'providers': [provider, second]})
        with self.assertRaises(ValueError):
            catalog.validate_policy({'providers': [{**provider, 'github_owners': 'example'}]})

    def test_original_summaries_do_not_copy_publisher_prose(self):
        value = row();value['description']='UNTRUSTED PUBLISHER TEXT';value['use_cases']=['Arbitrary copied claim']
        safe, _ = catalog.summarize_catalog([value])
        self.assertNotIn('UNTRUSTED',safe[0]['description'])
        self.assertNotIn('Arbitrary',str(safe[0]['use_cases']))

    def test_schema_rejects_unknown_fields_and_credential_urls(self):
        unknown = {**row(),'private_note':'Not public'}
        with self.assertRaises(ValueError):catalog.validate_rows([unknown])
        with self.assertRaises(ValueError):catalog.validate_rows([row(website_url='https://token:secret@example.com/')])
        with self.assertRaises(ValueError):catalog.validate_rows([row(),row()])

    def test_subset_csv_retains_complete_records_including_arrays(self):
        rows = [row(name='A comma, and "quote"'),row('project',type='Framework')]
        outputs, metadata = catalog.split_exports(rows)
        self.assertEqual(json.loads(outputs['skills/catalog.json']),[rows[0]])
        self.assertEqual(json.loads(outputs['projects/catalog.json']),[rows[1]])
        cells = list(csv.DictReader(io.StringIO(outputs['skills/catalog.csv'].decode())))[0]
        self.assertEqual(cells['name'],rows[0]['name'])
        self.assertEqual(json.loads(cells['categories']),rows[0]['categories'])
        self.assertEqual(metadata['skills']['entry_count'],1)

    def test_empty_subsets_have_valid_downloads_and_navigation(self):
        outputs, metadata = catalog.split_exports([])
        self.assertEqual(json.loads(outputs['skills/catalog.json']),[])
        self.assertEqual(metadata['projects']['entry_count'],0)
        browse = catalog.render_browse([],{})
        self.assertIn('skills/README.md',browse)
        self.assertIn('projects/README.md',browse)

    def test_readme_refresh_date_uses_recorded_import_and_render_keeps_it(self):
        manifest = {'last_refresh': {'at': '2026-11-08T22:28:30.144183+00:00'}}
        first = catalog.render_browse([], manifest)['README.md'].decode()
        second = catalog.render_browse([], manifest)['README.md'].decode()
        self.assertIn('Catalogue refreshed **November 8, 2026**.', first)
        self.assertEqual(first, second)
        self.assertEqual(manifest['last_refresh']['at'], '2026-11-08T22:28:30.144183+00:00')

    def test_readme_omits_unknown_or_malformed_refresh_date(self):
        for manifest in ({}, {'last_refresh': {}},
                         {'last_refresh': {'at': None}},
                         {'last_refresh': {'at': 'invalid'}},
                         {'last_refresh': {'at': 123}}):
            with self.subTest(manifest=manifest):
                readme = catalog.render_browse([], manifest)['README.md'].decode()
                self.assertNotIn('Catalogue refreshed', readme)

    def test_unverified_skill_terms_stay_excluded_after_import(self):
        policy = catalog.read_json(SCRIPT.parent.parent / 'data/curation.json')
        identifiers = {
            'community:c5c2fbd4-c40e-57b8-a317-6650f2c256f5',
            'community:ebeb65f3-cb97-5d8e-ad6b-45d9abbac8d9',
            'community:6816ca84-5c35-5c8b-8c1f-7bfaae75b1ed',
        }
        additions = [entry for entry in policy['additions'] if entry['id'] in identifiers]
        exclusions = [entry for entry in policy['exclusions'] if entry['id'] in identifiers]
        self.assertEqual({entry['id'] for entry in additions}, identifiers)
        self.assertEqual({entry['id'] for entry in exclusions}, identifiers)
        imported = [row(entry['id'], **entry['fields']) for entry in additions]
        applied = catalog.apply_curation(imported, {
            'schema_version': 1, 'additions': additions,
            'corrections': [], 'exclusions': exclusions,
        })
        self.assertEqual(applied, [])

    def test_shotos_instruction_terms_survive_imported_repository_license(self):
        policy = catalog.read_json(SCRIPT.parent.parent / 'data/curation.json')
        identifiers = {
            'community:e4840d7b-33e0-5a4b-8da2-034215a72903',
            'community:012e7a22-800c-587b-a2af-ac6c3c27f074',
        }
        additions = [entry for entry in policy['additions'] if entry['id'] in identifiers]
        corrections = [entry for entry in policy['corrections'] if entry['id'] in identifiers]
        self.assertEqual({entry['id'] for entry in corrections}, identifiers)
        imported = [row(entry['id'], **{**entry['fields'],
                        'license': 'MIT', 'license_scope': 'Repository default'})
                    for entry in additions]
        applied = catalog.apply_curation(imported, curation(
            additions=additions, corrections=corrections))
        self.assertEqual({entry['id'] for entry in applied}, identifiers)
        for entry in applied:
            self.assertEqual(entry['license'], 'CC-BY-4.0')
            self.assertIn('Companion Google Apps Script code uses MIT', entry['license_scope'])
            self.assertIn('Attribution', entry['license_scope'])

    def test_catalogue_license_review_covers_the_base_and_binds_retained_terms(self):
        root = SCRIPT.parent.parent
        audit = catalog.read_json(root/'data/catalogue-license-review-2026-11-22.json')
        decisions = audit['decisions']
        current = {r['id']: r for r in catalog.read_json(root/'catalog.json')}
        policy = catalog.read_json(root/'data/curation.json')
        excluded = {r['id'] for r in policy['exclusions']}
        self.assertEqual(len(decisions), 22949)
        self.assertEqual(len({r['id'] for r in decisions}), len(decisions))
        retained = {r['id'] for r in decisions if r['decision'] == 'retain'}
        self.assertEqual(retained - excluded, set(current) & {r['id'] for r in decisions})
        self.assertEqual(len(retained), audit['counts']['retained'])
        self.assertEqual(sum(r['decision'] == 'exclude' for r in decisions), audit['counts']['excluded'])
        for entry in decisions:
            with self.subTest(id=entry['id']):
                if entry['decision'] == 'exclude':
                    self.assertIn(entry['id'], excluded)
                    self.assertNotIn(entry['id'], current)
                    continue
                self.assertTrue(entry['license'])
                self.assertRegex(entry['commit'], r'^[a-f0-9]{40}$')
                self.assertTrue(entry['grants'])
                for grant in entry['grants']:
                    self.assertRegex(grant['blob'], r'^[a-f0-9]{40}$')
                    self.assertIn('/blob/'+entry['commit']+'/', grant['url'])

    def test_license_withdrawals_and_restricted_terms_survive_upstream_update(self):
        root = SCRIPT.parent.parent
        policy = catalog.read_json(root/'data/curation.json')
        audit = catalog.read_json(root/'data/catalogue-license-review-2026-11-22.json')
        withdrawn = next(r['id'] for r in audit['decisions'] if r['decision'] == 'exclude')
        current = catalog.read_json(root/'catalog.json')
        restricted = next(r for r in current if 'Snowflake-Skills-Service-Only' in r['license'])
        incoming = [{**r, 'license': 'MIT', 'license_scope': 'repository'}
                    if r['id'] == restricted['id'] else r for r in current]
        incoming.append(row(withdrawn))
        applied = {r['id']: r for r in catalog.apply_curation(incoming, policy)}
        self.assertNotIn(withdrawn, applied)
        self.assertEqual(applied[restricted['id']]['license'], restricted['license'])
        self.assertEqual(applied[restricted['id']]['license_scope'], restricted['license_scope'])
        self.assertIn('prohibited', restricted['license_scope'])

    def test_historical_source_absence_still_requires_an_explicit_exclusion(self):
        disabled = catalog.read_json(SCRIPT.parent.parent/'data/disabled-skills.json')['skills']
        exact = next(r for r in disabled if r.get('replacement', {}).get('kind') == 'exact')
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root/'data').mkdir()
            (root/catalog.CURATION).write_bytes(catalog.json_bytes(curation()))
            (root/catalog.POLICY).write_bytes(catalog.json_bytes(catalog.PREFERRED_PROVIDERS))
            (root/'data/disabled-skills.json').write_bytes(catalog.json_bytes({'skills': [exact]}))
            with self.assertRaisesRegex(ValueError, 'Exact replacement missing'):
                catalog.build_outputs([], {}, {}, root)
            src = exact['replacement']
            url = 'https://github.com/'+src['repository']+'/blob/'+src['commit']+'/'+src['path']
            exclusion = {'id': 'withdrawn', 'reason': 'Published skill terms could not be verified.',
                         'evidence': [{'url': url, 'checked_at': '2026-11-22', 'note': 'Licence scope review.'}]}
            (root/catalog.CURATION).write_bytes(catalog.json_bytes(curation(exclusions=[exclusion])))
            output, _ = catalog.build_outputs([], {}, {}, root)
            self.assertIn('Catalogue exclusion', output['skills/disabled.md'].decode())
            self.assertIn('Identical skill at original source', output['skills/disabled.md'].decode())

    def test_write_refuses_symlink_before_changing_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            external = root/'outside';external.mkdir()
            (root/'skills').symlink_to(external,target_is_directory=True)
            with self.assertRaises(ValueError):
                catalog.write_outputs({'README.md':b'new','skills/README.md':b'new'},{},root)
            self.assertFalse((root/'README.md').exists())

    def test_recovered_sources_and_historical_labels_are_consistent(self):
        root = SCRIPT.parent.parent
        disabled = catalog.read_json(root/'data/disabled-skills.json')['skills']
        skills = catalog.read_json(root/'skills/catalog.json')
        excluded_sources = catalog.excluded_source_reasons(root)
        restored = [r for r in disabled if r.get('replacement', {}).get('kind') == 'exact']
        related = [r for r in disabled if r.get('replacement', {}).get('kind') == 'related']
        self.assertEqual(len(restored), 7)
        self.assertEqual(len(related), 95)
        for entry in restored:
            source = entry['replacement']
            self.assertEqual(entry['old_blob'], source['blob'])
            url = 'https://github.com/'+source['repository']+'/blob/'+source['commit']+'/'+source['path']
            expected = 0 if (source['repository'].casefold(), source['path']) in excluded_sources else 1
            self.assertEqual(sum(row['website_url'] == url for row in skills), expected)
        for entry in related:
            self.assertNotEqual(entry['old_blob'], entry['replacement']['blob'])
            self.assertIn('Proprietary', entry['replacement']['license_notice'])
        page = (root/'skills/disabled.md').read_text()
        self.assertEqual(page.count('Identical skill at original source'), 7)
        self.assertEqual(page.count('Related source, not verified equivalent'), 95)

    def test_source_reviews_preserve_current_skills_and_explain_exclusions(self):
        import sys
        sys.path.insert(0, str(SCRIPT.parent))
        import finder_candidates
        root = SCRIPT.parent.parent
        disabled = catalog.read_json(root/'data/disabled-skills.json')['skills']
        skills = catalog.read_json(root/'skills/catalog.json')
        excluded_sources = catalog.excluded_source_reasons(root)
        reviews = [row['review'] for row in disabled if row.get('review')]
        self.assertEqual(len(reviews), 269)
        counts = {status: sum(r['status'] == status for r in reviews)
                  for status in ('available', 'resource', 'invalid', 'candidate', 'unavailable')}
        self.assertEqual(counts, {'available': 135, 'resource': 17, 'invalid': 3, 'candidate': 8, 'unavailable': 106})
        keys = [finder_candidates.component(row['website_url']) for row in skills]
        for review in reviews:
            if review['status'] == 'available':
                source = review['source']
                expected = 0 if review.get('license_notice') or (source['repository'].casefold(), source['path']) in excluded_sources else 1
                self.assertEqual(keys.count((source['repository'].casefold(), source['path'])), expected)
            if review['status'] == 'invalid':
                source = review['source']
                self.assertNotIn((source['repository'].casefold(), source['path']), keys)
                self.assertTrue('invalid YAML' in review['note'] or '1,064 characters' in review['note'])
            if review.get('license_notice'):
                source = review['source']
                self.assertNotIn((source['repository'].casefold(), source['path']), keys)
                self.assertIn('Proprietary', review['license_notice'])
        page = (root/'skills/disabled.md').read_text()
        self.assertIn('Publisher’s current file', page)
        self.assertIn('supporting documentation', page)

    def test_write_preserves_unowned_generated_name(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory);(root/'skills').mkdir()
            target = root/'skills/README.md';target.write_text('human authored')
            with self.assertRaises(ValueError):catalog.write_outputs({'skills/README.md':b'new'},{},root)
            self.assertEqual(target.read_text(),'human authored')

    def test_temporary_conflict_stops_before_any_output_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory);(root/'.catalog.json.tmp').write_text('preserve')
            with self.assertRaises(ValueError):
                catalog.write_outputs({'README.md':b'new','catalog.json':b'[]'},{},root)
            self.assertFalse((root/'README.md').exists())

    def test_obsolete_manual_page_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory);(root/'skills').mkdir()
            target = root/'skills/old.md';target.write_text('human authored')
            with self.assertRaises(ValueError):
                catalog.write_outputs({}, {'generated_markdown_files':['skills/old.md'],'files':{'skills/old.md':{}}},root)
            self.assertTrue(target.exists())

    def test_modified_owned_page_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            target = root/'README.md';target.write_text('local edits')
            previous = {'files':{'README.md':{'sha256':catalog.sha(b'original')}}}
            with self.assertRaises(ValueError):
                catalog.write_outputs({'README.md':b'regenerated'},previous,root)
            self.assertEqual(target.read_text(),'local edits')

    def test_empty_upstream_cannot_replace_catalogue(self):
        with self.assertRaises(ValueError):
            catalog.build({'catalog.json':[]})

    def test_regeneration_produces_identical_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory);(root/'data').mkdir()
            (root/catalog.CURATION).write_bytes(catalog.json_bytes(curation()))
            (root/catalog.POLICY).write_bytes(catalog.json_bytes(catalog.PREFERRED_PROVIDERS))
            (root/'data/disabled-skills.json').write_bytes(catalog.json_bytes({'skills': []}))
            rows, aliases = catalog.normalize([row()])
            first, manifest = catalog.build_outputs(rows,aliases,{},root)
            second, _ = catalog.build_outputs(rows,aliases,manifest,root)
            self.assertEqual(first,second)


if __name__ == '__main__':
    unittest.main()
