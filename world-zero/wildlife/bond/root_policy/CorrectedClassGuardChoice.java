package origins.partybond.root;
/** Exact existing class one-hit versus Guardian duration priority. No arbitrary
 * caller damage amount or source: choose only between the two independently
 * verified native heads after checking their native geometry prerequisites. */
final class CorrectedClassGuardChoice {
 enum Choice{NONE,CLASS,GUARDIAN}
 static Choice select(Stage33ClassGuardBank.Head oneHit,Stage33GuardianGuardBank.Head duration,boolean front,boolean grounded,boolean blocking){
  boolean c=oneHit!=null&&Stage33ClassGuardBank.allowed(oneHit.percent())&&(!oneHit.frontOnly()||front)&&(!oneHit.groundedOnly()||grounded);
  boolean g=duration!=null&&duration.kind()!=null&&!blocking&&(!duration.kind().frontal||front);
  // Reviewed Guardian duration has minimum 15%; reviewed ordinary one-hit
  // class talent maximum 12%. First-hit talent only strengthens Guardian.
  return g?Choice.GUARDIAN:c?Choice.CLASS:Choice.NONE;
 }
 private CorrectedClassGuardChoice(){}
}
