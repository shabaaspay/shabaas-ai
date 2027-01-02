import importlib.util,json,pathlib,unittest,copy
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('contract',root/'scripts/api_contract.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class ContractTests(unittest.TestCase):
 def setUp(self):self.source=json.loads((root/'restapi/operations.json').read_text())
 def test_bundle_retains_all_variants(self):
  result=mod.validate(self.source);op=result['paths']['/api/public/payment_initiation']['post']
  self.assertEqual(op['x-documentation-slug'],'createpaymentinitiation')
  self.assertEqual(op['x-operation-variants'][0]['x-documentation-slug'],'bookkeeperinitiatepayment')
  self.assertIn('/api/public/payment_initiation/refund',result['paths'])
 def test_unknown_reference_fails(self):
  self.source['operations']['post_api-public-authorization']['paths']['/api/public/authorization']['post']['responses']['200']['content']['application/json']['schema']['$ref']='#/components/schemas/DoesNotExist'
  with self.assertRaises(KeyError):mod.validate(self.source)
 def test_endpoint_component_names_do_not_collide(self):
  result=mod.validate(self.source)
  for kind,entries in result['components'].items():self.assertTrue(all('__' in name for name in entries))

 def test_contract_examples_do_not_expose_provider_namespace(self):
  self.assertNotRegex(json.dumps(self.source), r'(?i)monoova|maccount')
  cancel=self.source['operations']['delete_api-public-payment-agreement-cancel']['paths']['/api/public/payment_agreement/cancel']['delete']['responses']['404']['content']['application/json']['examples']['not_found']['value']
  self.assertEqual(cancel['message'], 'Payment agreement not found.')
  self.assertEqual(cancel['error_code'], 'PAM_SB_PAG_NOT_FOUND_ERROR')

 def test_standard_payment_schema(self):
  from jsonschema import Draft4Validator
  doc=json.loads((root/'restapi/shabaaspay-public-api.json').read_text())
  op=doc['paths']['/api/public/payment_initiation']['post']
  schema=op['requestBody']['content']['application/json']['schema']
  validator=Draft4Validator(dict(schema,components=doc['components']))
  examples=self.source['operations']['bookkeeperinitiatepayment']['paths']['/api/public/payment_initiation']['post']['requestBody']['content']['application/json']['examples']
  for body in [{'payment_initiation':{'payid':'example@sbpay.au','amount':10}},
               {'payment_initiation':{'payment_agreement_id':'fixture','amount':10}},
               *[row['value'] for row in examples.values()]]:
   validator.validate(body)
  for body in [{},{'payment_initiation':{'amount':10}},{'payment_initiation':{'payid':'example@sbpay.au'}}]:
   self.assertFalse(validator.is_valid(body))
  reversed_source={'format_version':1,'operations':dict(reversed(list(self.source['operations'].items())))}
  self.assertEqual(doc,mod.validate(reversed_source))

 def test_unknown_duplicate_cannot_become_payment_variant(self):
  ops=self.source['operations']
  for slug in ['createpaymentinitiation','post_api-public-authorization']:
   with self.subTest(slug=slug):
    ops['unexpected']=copy.deepcopy(ops[slug])
    with self.assertRaisesRegex(ValueError,'Unexpected duplicate operation'):
     mod.validate(self.source)
    del ops['unexpected']
