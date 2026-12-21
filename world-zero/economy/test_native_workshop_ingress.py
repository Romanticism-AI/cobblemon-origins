"""Current exact native mailbox independent callback join, no actual service."""
from dataclasses import replace
import unittest
import native_workshop_ingress as i
import test_workshop_current_commercial_custody as c
import test_workshop_native_cas as f
from iceglass_commercial_miner import Refused
class Host:
 def __init__(self):
    self.m=i.Mailbox(f.OWNER,i.SHELF_GEOMETRY,i.BRIDGE,7,'zapdos',22,100,3)
    self.c=i.Callback(f.U(99),f.OWNER,f.WORLD,f.SESSION,7,'zapdos',22,99,3,'plain_owfn_input_trigger',True,True,True)
    self.approved=True
 def mailbox(self,owner):return self.m
 def independent_callback(self,m):return self.c
 def verified_current_scope(self,*_):return self.approved
class Ingress(unittest.TestCase):
 @classmethod
 def setUpClass(cls):c.CurrentCustody.setUpClass();cls.book=c.CurrentCustody.book
 def test_exact_current_kind_and_nonce(self):
    host=Host();kind,request=i.join(host,f.OWNER,f.WORLD,self.book);self.assertEqual((kind,request.recipe,request.grade),('craft','stormfern_wrap',2));self.assertEqual(request,i.join(host,f.OWNER,f.WORLD,self.book)[1])
    host.m=replace(host.m,code=82);host.c=replace(host.c,code=82,event=f.U(100))
    kind,field=i.join(host,f.OWNER,f.WORLD,self.book);self.assertEqual((kind,field.key,field.grade),('field','reedlock_poultice',2));self.assertNotEqual(request.nonce,field.nonce)
 def test_wrong_owner_stage_callback_or_stale_profile_refuses(self):
    h=Host()
    for edit in (dict(tick=98),dict(profile=8),dict(leave_count=4),dict(owner=f.U(27)),dict(kind='chat'),dict(accepted=False),dict(code=82),dict(world=f.U(4))):
      old=h.c;h.c=replace(old,**edit)
      with self.assertRaises(Refused):i.join(h,f.OWNER,f.WORLD,self.book)
      h.c=old
    for edit in (dict(owner=f.U(27)),dict(stage='f'*64),dict(bridge='f'*64),dict(realm='moltres'),dict(code=82)):
      old=h.m;h.m=replace(old,**edit)
      with self.assertRaises(Refused):i.join(h,f.OWNER,f.WORLD,self.book)
      h.m=old
    h.approved=False
    with self.assertRaises(Refused):i.join(h,f.OWNER,f.WORLD,self.book)

 def test_cross_ledger_event_nonce_fence(self):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    h=Host();kind,request=i.join(h,f.OWNER,f.WORLD,self.book)
    with TemporaryDirectory() as d:
      path=Path(d)/'fence';F=i.IngressFence(path,f.WORLD,create=True);F.reserve(kind,request);F.close()
      h.m=replace(h.m,code=82);h.c=replace(h.c,code=82)
      kind,field=i.join(h,f.OWNER,f.WORLD,self.book);self.assertEqual(request.nonce,field.nonce)
      F=i.IngressFence(path,f.WORLD)
      with self.assertRaises(Refused):F.reserve(kind,field)
      F.close()
