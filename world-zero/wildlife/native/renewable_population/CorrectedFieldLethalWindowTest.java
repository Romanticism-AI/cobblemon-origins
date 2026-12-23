package origins.nativeproof;
/** Detached exact structural receipt window only; native authenticated field source is not manufactured. */
final class CorrectedFieldLethalWindowTest{
 private static int count;
 private static void ok(boolean x){count++;if(!x)throw new AssertionError("lethal receipt window check "+count);}
 public static void main(String[] args){
  int hp=Float.floatToRawIntBits(1.25f),zero=Float.floatToRawIntBits(0f),negzero=Float.floatToRawIntBits(-0f);
  ok(CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,79,true,true,true,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,81,true,true,true,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(-1,-1,true,true,true,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,false,true,true,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,false,true,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,false,hp,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,zero,zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,Float.floatToRawIntBits(Float.NaN),zero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,hp,hp,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,hp,negzero,3,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,hp,zero,0,0));
  ok(!CorrectedFieldCombatHost.lethalBoundary(80,80,true,true,true,hp,zero,3,1));
  ok(!CorrectedFieldCombatHost.transformed()); // no transformed runtime in compile fixture
  System.out.println("Exact field lethal profile-only window checks="+count+"; same-tick-only, no live admission");
 }
}
