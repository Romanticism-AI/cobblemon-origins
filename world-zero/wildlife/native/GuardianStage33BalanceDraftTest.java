package origins.nativeproof;
import java.util.*;
final class GuardianStage33BalanceDraftTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    static final Map<String,String> SCOPE=Map.of("deployment","1".repeat(32),"world","2".repeat(32),"archive",Stage33NativeEventSpool.ARCHIVE,
        "stage",Stage33NativeEventSpool.STAGE,"packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
    static List<GuardianLoadoutObservation.MoveRead> slots(GuardianStage33BalanceDraft.Profile p){
        var a=new ArrayList<GuardianLoadoutObservation.MoveRead>();for(var m:p.moves())a.add(new GuardianLoadoutObservation.MoveRead(m.id(),m.pp(),m.pp()));
        while(a.size()<4)a.add(null);return a;
    }
    public static void main(String[] args){
        var ready=new GuardianLoadoutObservation.Readiness(20,20,false,false);
        need(GuardianStage33BalanceDraft.profiles().size()==18,"nine distinct sites plus paired supports and optional repeat");
        for(var p:GuardianStage33BalanceDraft.profiles()){
            var a=slots(p);
            need(GuardianStage33BalanceDraft.shape(p,p.species(),true,p.level(),p.ability(),ready,a),"exact stock draft shape");
            need(!GuardianStage33BalanceDraft.shape(p,p.species(),true,p.level()+1,p.ability(),ready,a),"wrong level");
            need(!GuardianStage33BalanceDraft.shape(p,p.species(),true,p.level(),"invalid",ready,a),"wrong ability");
            var wrong=new ArrayList<>(a);var m=wrong.getFirst();wrong.set(0,new GuardianLoadoutObservation.MoveRead(m.id(),m.pp()-1,m.maxPp()));
            need(!GuardianStage33BalanceDraft.shape(p,p.species(),true,p.level(),p.ability(),ready,wrong),"changed stock PP");
        }
        var r=GuardianStage33BalanceDraft.Rotation.reviewOnly(true,SCOPE,GuardianStage33BalanceDraft.REEDGLASS,"3".repeat(32)).orElseThrow();
        var legal=Set.of("watersport","bubble");
        var one=r.next(1,20,20,legal).orElseThrow();need(one.move().equals("watersport"),"one opening");
        need(r.next(1,20,20,legal).isEmpty(),"one pending turn");
        need(!r.accept(new GuardianStage33BalanceDraft.Intent(one.move(),one.phase(),one.turn(),one.targetOffset())),"other object cannot accept");
        need(r.accept(one)&&!r.accept(one),"exact once");
        for(int i=2;i<10;i++){var x=r.next(i,20,20,legal).orElseThrow();need(x.move().equals("bubble")&&r.accept(x),"bubble after one opener");}
        for(int parity=0;parity<2;parity++){
            var f=GuardianStage33BalanceDraft.Rotation.reviewOnly(true,SCOPE,GuardianStage33BalanceDraft.FULGAR,"4".repeat(31)+parity).orElseThrow();
            int sig=parity,basic=0;
            for(int turn=1;turn<=20;turn++){
                boolean pressure=turn>=11;int hp=pressure?5:20;
                var x=f.next(turn,hp,20,Set.of("tackle","thundershock")).orElseThrow();
                boolean burst=turn%(pressure?3:4)==0;
                need(x.move().equals(burst?"thundershock":"tackle"),"exact stock cadence");
                need(x.targetOffset()==(burst?sig++:basic++),"separate target chronology avoids even cadence fixed seat");
                need(f.accept(x),"accepted once");
            }
        }
        need(GuardianStage33BalanceDraft.Rotation.reviewOnly(false,SCOPE,GuardianStage33BalanceDraft.FULGAR,"3".repeat(32)).isEmpty(),"inert default");
        var wrong=new HashMap<>(SCOPE);wrong.put("archive","0".repeat(64));
        need(GuardianStage33BalanceDraft.Rotation.reviewOnly(true,wrong,GuardianStage33BalanceDraft.FULGAR,"3".repeat(32)).isEmpty(),"wrong map scope");
        var f=GuardianStage33BalanceDraft.Rotation.reviewOnly(true,SCOPE,GuardianStage33BalanceDraft.FULGAR,"3".repeat(32)).orElseThrow();
        var x=f.next(1,20,20,Set.of("thundershock")).orElseThrow();need(x.move().equals("thundershock")&&f.nativePreview(x,null,null).isEmpty(),"native invalid no response");
        need(f.refuse(x)&&!f.accept(x)&&f.next(1,20,20,Set.of("tackle")).isPresent(),"refused candidate does not consume turn");
        for(var p:List.of(GuardianStage33BalanceDraft.MORAINE,GuardianStage33BalanceDraft.CINDERLINE,GuardianStage33BalanceDraft.WHITEOUT,GuardianStage33BalanceDraft.THUNDERHEAD,GuardianStage33BalanceDraft.ASHENCROWN)){
            var a=GuardianStage33BalanceDraft.Rotation.reviewOnly(true,SCOPE,p,"3".repeat(32)).orElseThrow();
            var legalMoves=new HashSet<String>();for(var m:p.moves())legalMoves.add(m.id());
            var opener=a.next(1,20,20,legalMoves).orElseThrow();need(opener.move().equals(p.opening())&&a.accept(opener),"one thematic opener");
            for(int turn=2;turn<=p.steadyRhythm();turn++){var q=a.next(turn,20,20,legalMoves).orElseThrow();if(turn==p.steadyRhythm())need(q.move().equals(p.signature()),"elemental thematic signature retained");need(a.accept(q),"stock turn accepted");}
        }
        System.out.println("Stage33 stock thematic provisional balance "+n+" pure shape/rotation cases PASS; no authority or native choice");
    }
}
