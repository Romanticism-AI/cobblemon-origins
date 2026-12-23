package origins.huntxp;
/** Detached exact selection predicate of the actual native reward host. */
public final class CorrectedProgressionPreclaimTest{
 public static void main(String[] args){
  Object exactClaim=new Object();int checks=0;
  for(boolean started:new boolean[]{false,true})for(boolean held:new boolean[]{false,true})for(Object token:new Object[]{null,exactClaim}){
   if(CorrectedProgressionAdmission.offerable(started,held,token)!=(started&&!held&&token==null))throw new AssertionError("wrong exact pre-claim re-offer frontier");checks++;
  }
  if(!CorrectedProgressionAdmission.offerable(true,false,null)||!CorrectedProgressionAdmission.offerable(true,false,null)||CorrectedProgressionAdmission.offerable(true,false,exactClaim)||CorrectedProgressionAdmission.offerable(true,true,null))throw new AssertionError("transient retry or post-claim duplicate");
  System.out.println("PASS "+(checks+4)+" progression preclaim retry/claimed/held selection checks; detached only, no owner authority");
 }
}
