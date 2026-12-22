#!/usr/bin/env python3
"""Actual durable signed Python frame to detached native Java typed reader."""
import argparse,hmac,subprocess
from pathlib import Path
from mode_v2_native_control import *
from test_mode_v2_worker import Cases
from test_cadence import uid

def main():
    ap=argparse.ArgumentParser();ap.add_argument('classpath');args=ap.parse_args()
    t=Cases();t.setUp()
    try:
        t.prep_apply(t.slot,ORDINARY,10,11,20,21);t.prep_apply(t.other,CAPTURE,30,31,40,41,42);t.bind(t.slot,110);t.bind(t.other,110)
        sc=t.s.fields();sc.pop('modeSchema');stage=dict(scope=sc,rootPathSha='a'*64,rootDevice='1',rootInode='2',orderedEnabled=['vanilla'],issuedTick=100,expiresTick=130)
        raw=canonical(['ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1',stage]);st=Ack(raw,hmac.digest(b'x'*32,raw,'sha256'))
        epoch=signed_control_epoch(t.x,uid(3),1,110,130,st.payload,st.tag,b'x'*32,b'e'*32)
        witness=signed_capture_witness(t.x,t.other.slot,1,b'w'*32)
        row=t.x.db.execute("SELECT ball_payload,ball_tag FROM capture_preparations WHERE slot=?",(t.other.slot,)).fetchone();paid=Ack(row[0],row[1]);p=json.loads(row[0])
        selection=canonical([SELECTION,p,2,'RESERVED',110,130]);selection=Ack(selection,hmac.digest(b'k'*32,selection,'sha256'))
        proj=canonical(['ORIGINS-STAGE33-DURABLE-REGIONAL-PROJECTION-V1',dict(scope=sc,actor=uid(40).hex,session=uid(41).hex,realm='Zapdos',characterLevel=7,regionalMilestoneLevel=6,observed=110,nativeRegionalProofSha='a'*64)])
        records=dict(projections=[Ack(proj,hmac.digest(b'h'*32,proj,'sha256'))],slots=[signed_slot_view(t.x,t.slot.slot,ORDINARY,'BOUND',110,130,6000,b'd'*32),signed_slot_view(t.x,t.other.slot,CAPTURE,'BOUND',110,130,6000,b'd'*32)],paid=[paid],stock=[selection],stockPreviews=[],captureWitnesses=[witness],ordinaryRetired=[],captureRetired=[],failedRemoval=[],missedRemoval=[])
        root=t.path/'frames';root.mkdir(mode=0o700);good=publish_control_frame(t.x,root,epoch,st,records,b'x'*32,b'e'*32)
        assert good==publish_control_frame(t.x,root,epoch,st,records,b'x'*32,b'e'*32)
        badroot=t.path/'badframes';badroot.mkdir(mode=0o700);bad=badroot/good.name;data=json.loads(good.read_bytes());data['tag']='0'*64;bad.write_bytes(canonical(data));bad.chmod(0o600)
        subprocess.run(['java','-ea','-cp',args.classpath,'origins.nativeproof.ModeV2ControlFrameTest',str(good),str(bad),json.loads(witness.payload)[1]['witness']],check=True,timeout=20)
    finally:t.tearDown()
if __name__=='__main__':main()
