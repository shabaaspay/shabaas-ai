import importlib.util,json,pathlib,unittest,copy
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('contract',root/'scripts/api_contract.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class ContractTests(unittest.TestCase):
 def setUp(self):self.source=json.loads((root/'restapi/operations.json').read_text())
 def test_agreement_identifiers(self):
  op=self.source['operations']['post_api-public-payment-agreement']
  schema=op['components']['schemas']['CreatePaymentAgreementRequest']
  self.assertNotIn('pay_id',schema['required'])
  bank,payid=schema['oneOf']
  self.assertEqual(bank,{'required':['bsb','account_number'],'properties':{'type':{'enum':['bsb']}}})
  self.assertEqual(payid,{'required':['pay_id'],'properties':{'type':{'not':{'enum':['bsb']}}}})
  self.assertIn('400',op['paths']['/api/public/payment_agreement']['post']['responses'])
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
