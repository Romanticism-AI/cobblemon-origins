package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;
final class GuardianReedglassSoloSeatAuthorityTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    static String id(int i){return new UUID(0,i).toString();}
    static byte[] raw(String[] a){return String.join("\n",a).getBytes(StandardCharsets.US_ASCII);}
    static GuardianReedglassSoloSeatAuthority.Ticket verify(byte[] k,String[] v,Instant t,GuardianMultiLateInstalledWorldTrust.Stage s){
        byte[] r=raw(v);return GuardianReedglassSoloSeatAuthority.verify(k,r,GuardianMultiReviewReceipt.mac(k,r),t,s);
    }
    static String[] fields(GuardianMultiLateInstalledWorldTrust.Stage s){
        var a=new ArrayList<>(List.of(s==null?GuardianReedglassSoloSeatAuthority.FORMAT:GuardianReedglassSoloSeatAuthority.LATE_FORMAT,id(1),"3".repeat(32),
            s==null?GuardianReedglassSoloRoster.MAP:GuardianReedglassSoloRoster.LATE_MAP,s==null?GuardianReedglassSoloRoster.PIN:GuardianReedglassSoloRoster.LATE_PIN,
            id(2),id(3),id(4),id(5),"cobblemon:magikarp","3","2","100","1200","1800","10030","explicit-linked-solo-post-survey"));
        if(s!=null)a.addAll(List.of(s.code,s.archive,s.packset));return a.toArray(String[]::new);
    }
    public static void main(String[] args){
        byte[] key=new byte[32];Arrays.fill(key,(byte)80);var now=Instant.ofEpochSecond(10000);
        for(var s:Arrays.asList(null,GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31,GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32)){
            var v=fields(s);var t=verify(key,v,now,s);need(t!=null&&t.nonce()==100&&t.stage()==s,"exact seat");
            var scores=new HashMap<>(GuardianReedglassSoloSeatAuthority.exact(t));scores.put("ocs_deaths",0);scores.put("ocs_dm",0);scores.put("ocs_exit",-1);
            need(GuardianReedglassSoloSeatAuthority.scoreMatch(t,k->scores.getOrDefault(k,Integer.MIN_VALUE)),"actual solo stage4");
            for(var k:GuardianReedglassSoloSeatAuthority.exact(t).keySet()){
                var changed=new HashMap<>(scores);changed.put(k,changed.get(k)+1);
                need(!GuardianReedglassSoloSeatAuthority.scoreMatch(t,x->changed.getOrDefault(x,Integer.MIN_VALUE)),"changed "+k);
            }
            scores.put("ocs_exit",100);need(!GuardianReedglassSoloSeatAuthority.scoreMatch(t,k->scores.getOrDefault(k,Integer.MIN_VALUE)),"returned solo cannot reuse");
            scores.put("ocs_exit",-1);scores.put("ocs_deaths",1);need(!GuardianReedglassSoloSeatAuthority.scoreMatch(t,k->scores.getOrDefault(k,Integer.MIN_VALUE)),"changed death");
            for(int i=0;i<v.length;i++){
                var b=v.clone();b[i]="invalid";need(verify(key,b,now,s)==null,"wrong field "+i);
            }
            for(int i=5;i<=8;i++){var b=v.clone();b[i]=id(1);need(verify(key,b,now,s)==null,"aliased identity");}
            var b=v.clone();b[10]="2";need(verify(key,b,now,s)==null,"below level 3");
            b=v.clone();b[14]="13201";need(verify(key,b,now,s)==null,"too long ticket");
            for(var other:Arrays.asList(null,GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31,GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32))
                if(other!=s)need(verify(key,v,now,other)==null,"cross stage");
        }
        need(GuardianReedglassSoloSeatAuthority.openReviewed(false,null,null,key,null,null,null,null).isEmpty(),"inert");
        System.out.println("Reedglass exact signed native solo survey seat "+n+" pure positive/refusal tests PASS; no runtime");
    }
}
