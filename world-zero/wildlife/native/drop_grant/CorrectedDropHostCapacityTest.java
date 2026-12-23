package origins.wilddrops;

/** Exercises the exact per-native-tick DROP projection drain used by the host.
 * Counter/queue fixture only; not an authorized online player or drop mutation. */
public final class CorrectedDropHostCapacityTest{
 private static void check(int active,int seen,int[] increments,int expectedPolls,int wantActive,int wantSeen){
  int[] got={active,seen,0};
  CorrectedDropHostTransport.drainProjectionQuotes(()->got[0],()->got[1],()->{int i=got[2]++;if(increments[i]!=0){got[0]++;got[1]++;}});
  if(got[2]!=expectedPolls||got[0]!=wantActive||got[1]!=wantSeen||got[0]>32||got[1]>100000)throw new AssertionError(java.util.Arrays.toString(got));
 }
 public static void main(String[] args){
  check(31,10,new int[]{1,1},1,32,11);
  check(10,99999,new int[]{1,1},1,11,100000);
  check(31,99999,new int[]{1,1},1,32,100000);
  check(30,99998,new int[]{1,1},2,32,100000);
  check(32,20,new int[]{1,1},0,32,20);
  check(5,100000,new int[]{1,1},0,5,100000);
  check(31,99999,new int[]{0,1},2,32,100000);
  check(31,99999,new int[]{0,0},2,31,99999);
  check(29,99997,new int[]{1,1},2,31,99999);
  System.out.println("PASS exact corrected DROP bounded drain: nine capacity and rejected-quote cases");
 }
}
