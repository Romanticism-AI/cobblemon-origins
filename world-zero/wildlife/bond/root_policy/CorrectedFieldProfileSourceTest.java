package origins.partybond.root;

import java.util.*;
import origins.nativeproof.CorrectedOriginScope;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Native-classpath exact scope refusals only. No fake player/session/profile. */
public final class CorrectedFieldProfileSourceTest{
 private static int checks;private static void check(boolean x){if(!x)throw new AssertionError("field profile source "+checks);checks++;}
 private static String h(char c){return String.valueOf(c).repeat(64);}
 public static void main(String[] args){
  UUID world=new UUID(0,2),deployment=new UUID(0,1);
  var s=new CorrectedOriginScope(deployment,world,"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba","cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65","ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390","1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296","cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e",CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  var f=new CorrectedNativeOwnerFence.Scope(world,deployment,s.stage(),s.archive(),s.packset(),h('a'));
  check(CorrectedFieldProfileSource.scopeMatches(s,f,h('a')));
  check(!CorrectedFieldProfileSource.scopeMatches(s,f,h('b')));
  check(!CorrectedFieldProfileSource.scopeMatches(s,new CorrectedNativeOwnerFence.Scope(world,new UUID(0,9),s.stage(),s.archive(),s.packset(),h('a')),h('a')));
  check(!CorrectedFieldProfileSource.scopeMatches(s,new CorrectedNativeOwnerFence.Scope(new UUID(0,9),deployment,s.stage(),s.archive(),s.packset(),h('a')),h('a')));
  check(!CorrectedFieldProfileSource.scopeMatches(s,new CorrectedNativeOwnerFence.Scope(world,deployment,s.stage(),h('b'),s.packset(),h('a')),h('a')));
  check(!CorrectedFieldProfileSource.scopeMatches(s,new CorrectedNativeOwnerFence.Scope(world,deployment,s.stage(),s.archive(),h('b'),h('a')),h('a')));
  check(!CorrectedFieldProfileSource.scopeMatches(null,f,h('a')));
  check(!CorrectedFieldProfileSource.scopeMatches(s,null,h('a')));
  try{new CorrectedFieldProfileSource(true,null,null,s,new UUID(0,3),null,null,null,h('a'));throw new AssertionError("fake native profile admitted");}catch(IllegalArgumentException required){checks++;}
  System.out.println("Corrected field profile source checks="+checks+"; detached scope/refusal only, no authenticated actor fabricated");
 }
}
