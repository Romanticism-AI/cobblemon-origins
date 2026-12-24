"""Versioned evidence review, not a live runtime or approval gate.

V90 exact published source and later separately scoped native/mock review
receipts are not interchangeable with a real authenticated alpha journey.
Reject changed evidence bytes rather than silently counting them.
"""
from pathlib import Path
from hashlib import sha256
import json
from dec22_alpha_review_gate import NEXT,need
ROOT=Path(__file__).resolve().parent/'evidence'
PINS={
 'compile':('Dec23-Native-Recovery-V90-Offline.json','85a73a42afa296e4508d1bc4cc1d418d696574a144111977b5edac570957d602'),
 'package':('Dec23-Corrected-Runtime-Readiness-V90-OFF.json','7eda5a6f29e9ea01c5c24dad3b61dc032f43691bdddf5bf5f3d31592e6b5800d'),
 'joint':('Dec23-Integrated-Native-Transform-V90-Exact-OFF.json','e286109bef5cfbc39640ab5c90b49fbc3b178628b5a6fbf550a828123abda3cf'),
 'explicitDenial':('Dec24-Explicit-V90-Missing-Manifest-Native-Denial-OFF.json','33c6605c259887ca68569ac93e8dbde0b5d8818ab8458470e50e50a542036da4'),
 'atlas':('Dec24-Native-Wayfarers-Rest-Atlas-OFF.json','7e3b8365bab706143d90fb37c0355d0757916515045496d9d8408bb3342d8c31'),
 'talents':('Dec23-Corrected-Six-Class-Talent-Matrix-OFF.json','be3ebe395d5de2d8a286ca9166e28e7dee0ed2cb18818b6b360944b13bb3e341'),
 'stockCapture':('Dec23-Actual-Stock-Capture-Save-Population-OFF.json','9c3b4d5f855b0e5299bfffbf2761f7decb3522a2afa1be59e58f6cba26f80c09'),
 'stockFishing':('Dec24-Actual-Stock-Fishing-Bite-OFF.json','5009566cf8d8c894fbd5894d6b59080e1525902755ccdafef3084a66716ffbef'),
 'retirement':('Dec24-Corrected-Guardian-Saved-Stage-History-OFF.json','a6f5d044e33c1417bbbe238dcb3703baad25b4c30f80a5e6384470d2d22675bc'),
}
def review(root=ROOT):
 rows={}
 for k,(n,pin) in PINS.items():
  raw=(root/n).read_bytes();need(sha256(raw).hexdigest()==pin,'changed exact evidence '+n);rows[k]=json.loads(raw)
 c,p,j,x,a,t,b,f,r=(rows[k]for k in PINS)
 need(c['typedCompile'] and len(c)==793 and c['modActivated'] is False and '224 candidate typed routes, 76/90 families' in c['correctedCombatRosterOffline'],'wrong source proof')
 need(p['compiledRosterComplete'] and p['runtimeActivated'] is False and p['alphaReady'] is False and j['compileReferenceManifestSha256']==p['classManifestSha256'],'foreign compiled artifact')
 need(j['actualGameTestServerExecuted'] and j['classReferenceSourceExact'] and not j['mixedSourcePreview'] and j['allRequiredMarkers']==37 and len(j['jointMixins'])==61 and len(j['tests'])==3 and not j['nativePrivateRuntimeActivated'] and not j['nativeAuthenticatedClientObserved'],'wrong isolated joint proof')
 need(x['actualNativeLauncherExecuted'] and x['nativeEntrypointRefusedMissingIndependentAuthorization'] and x['worldReadinessObserved'] is False and x['alphaReady'] is False,'wrong explicit refusal proof')
 need(a['physicalTopCount']==13422734 and a['runtimeActivated'] is False and a['visualApproval'] is False,'wrong separate atlas proof')
 need(t['passed'] and (t['totalBranches'],t['totalRoles'],t['assertions'])==(108,6,1400397) and t['runtimeMounted'] is False,'foreign detached talent proof')
 need(b['actualGameTestServerExecuted'] and b['actualStockCaptureFixtureOnly'] and len(b['tests'])==3 and not b['nativeAuthenticationObserved'] and not b['productionRuntimeMounted'],'wrong stock capture proof')
 need(f['actualNativeNaturalReadyObserved'] and f['actualNativeDiscardNoLootObserved'] and f['unmountedStockReelObserved'] and not f['nativePaidFishingActivated'] and not f['nativeAuthenticationObserved'],'wrong stock fishing proof')
 need(r['strictJdk21Compile'] and r['clockedActualSavedNbtRelayPasses']==3 and r['nativeLaterSaveObserved'] is False and r['authenticatedPlayers'] is False and not r['productionActivation'],'wrong independent retirement proof')
 return {'schema':'origins/dec24-alpha-review-gate/11','ready':False,'exactSourceCommit':'4dec4eecddb101a0a81bb66ab192da94af283f58','exactPublishedEvidenceCommit':'87e67b860eed085feda1fc090bb1d46a00e9f381','selectedNativeGeometry':p['geometry'],'separateLatestReviewedAtlas':a['geometry'],'nativeAuthenticatedClientObserved':False,'noAutomaticPromotion':True,'nativeActivation':False,'separateEvidence':{k:{'file':v[0],'sha256':v[1]} for k,v in PINS.items()},'reviewFacts':{'exactV90CompileReportFields':len(c),'exactV90NativeJointMarkers':37,'exactV90NativeMixins':61,'exactV90NativeJointTests':3,'explicitMissingManifestNativeRefusalPassed':True,'stockCaptureTests':3,'stockFishingTests':2,'candidateTypedRoutes':224,'candidateRootFamilies':76,'heldRootFamilies':14,'detachedTalentMatrixBranches':108,'detachedTalentMatrixAssertions':t['assertions'],'separateAtlasNativeOccupiedColumns':a['physicalTopCount'],'separateAtlasNativeVisualApproval':False,'guardianHistoricalSavedNbtRelays':3,'guardianLaterSaveActualNativeProof':False},'unmet':{k:{'status':'UNMET','nextNativeAcceptance':v}for k,v in NEXT.items()}}
if __name__=='__main__':print(json.dumps(review(),sort_keys=True,indent=2))
