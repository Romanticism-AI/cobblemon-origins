package origins.nativeproof;
final class GuardianSoloDamageEvidenceTest {
    public static void main(String[] args){
        int n=0;
        for(int max=1;max<=20;max++)for(int before=-1;before<=max+1;before++)for(int after=-1;after<=max+1;after++)
            for(int mask=0;mask<8;mask++){
                boolean one=(mask&1)!=0,turn=(mask&2)!=0,fresh=(mask&4)!=0;
                int expected=mask==7&&before>0&&before<=max&&after>=0&&after<before?before-after:0;
                if(GuardianSoloDamageEvidence.reduction(before,after,max,one,turn,fresh)!=expected)throw new AssertionError();n++;
            }
        if(GuardianSoloDamageEvidence.attach(null,null,null)!=null||GuardianMultiHpBoundary.soloBegin(null)!=null)throw new AssertionError();
        System.out.println("Solo native direct HP reduction and missing attachment "+(n+2)+" pure cases PASS; no live Mixin");
    }
}
