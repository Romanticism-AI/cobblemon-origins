package origins.partybond.root;

import java.util.concurrent.atomic.AtomicReference;

final class HunterPrimaryDamageTest {
    private static int tested;
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(tested+1));tested++;}
    public static void main(String[] args)throws InterruptedException {
        Object a=new Object(),t=new Object(),s=new Object(),other=new Object();
        var first=new AtomicReference<Object>();
        int[] vanilla={0};
        need(HunterPrimaryDamage.current(a,t,s)==null);
        need(HunterPrimaryDamage.call(a,t,s,()->{
            vanilla[0]++;
            first.set(HunterPrimaryDamage.current(a,t,s));
            need(first.get()!=null&&first.get()==HunterPrimaryDamage.current(a,t,s));
            need(HunterPrimaryDamage.current(other,t,s)==null);
            need(HunterPrimaryDamage.current(a,other,s)==null);
            need(HunterPrimaryDamage.current(a,t,other)==null);
            var workerResult=new AtomicReference<Object>();
            Thread worker=new Thread(()->workerResult.set(HunterPrimaryDamage.current(a,t,s)));
            worker.start();
            try{worker.join();}catch(InterruptedException e){throw new AssertionError(e);}
            need(workerResult.get()==null);
            return true;
        }));
        need(vanilla[0]==1&&HunterPrimaryDamage.current(a,t,s)==null);
        need(!HunterPrimaryDamage.call(a,t,s,()->{
            vanilla[0]++;
            var next=HunterPrimaryDamage.current(a,t,s);
            need(next!=null&&next!=first.get());
            need(HunterPrimaryDamage.call(a,other,s,()->{
                vanilla[0]++;
                need(HunterPrimaryDamage.current(a,t,s)==null);
                need(HunterPrimaryDamage.current(a,other,s)==null);
                return true;
            }));
            need(HunterPrimaryDamage.current(a,t,s)==null);
            return false;
        }));
        need(vanilla[0]==3&&HunterPrimaryDamage.current(a,t,s)==null);
        var vanillaError=new IllegalStateException("unchanged");
        try{
            HunterPrimaryDamage.call(a,t,s,()->{throw vanillaError;});
            throw new AssertionError("was swallowed");
        }catch(IllegalStateException caught){need(caught==vanillaError);}
        need(HunterPrimaryDamage.current(a,t,s)==null);
        need(HunterPrimaryDamage.call(a,a,s,()->HunterPrimaryDamage.current(a,a,s)==null));
        need(HunterPrimaryDamage.call(a,t,null,()->HunterPrimaryDamage.current(a,t,null)==null));
        int[] marked={0};
        need(HunterPrimaryDamage.call(a,t,s,()->{
            Object exact=HunterPrimaryDamage.current(a,t,s);
            need(HunterPrimaryDamage.defer(exact,()->{
                need(HunterPrimaryDamage.current(a,t,s)==exact);
                marked[0]++;
            }));
            need(marked[0]==0); // AFTER did not deliver while Cobblemon can still veto.
            return true;
        }));
        need(marked[0]==1);
        need(!HunterPrimaryDamage.call(a,t,s,()->{
            need(HunterPrimaryDamage.defer(HunterPrimaryDamage.current(a,t,s),()->marked[0]++));
            return false;
        }));
        need(marked[0]==1);
        try {
            HunterPrimaryDamage.call(a,t,s,()->{
                need(HunterPrimaryDamage.defer(HunterPrimaryDamage.current(a,t,s),()->marked[0]++));
                throw vanillaError;
            });
            throw new AssertionError("original damage exception swallowed");
        }catch(IllegalStateException found){need(found==vanillaError);}
        need(marked[0]==1&&HunterPrimaryDamage.current(a,t,s)==null);
        need(HunterPrimaryDamage.call(a,t,s,()->{
            var exact=HunterPrimaryDamage.current(a,t,s);
            need(!HunterPrimaryDamage.defer(first.get(),()->marked[0]++));
            need(HunterPrimaryDamage.defer(exact,()->marked[0]++));
            HunterPrimaryDamage.noticeAfterStage(t,other);
            return true;
        }));
        need(marked[0]==1);
        need(HunterPrimaryDamage.call(a,t,s,()->{
            var exact=HunterPrimaryDamage.current(a,t,s);
            need(HunterPrimaryDamage.defer(exact,()->marked[0]++));
            need(!HunterPrimaryDamage.defer(exact,()->marked[0]++));
            return true;
        }));
        need(marked[0]==1);
        need(HunterPrimaryDamage.call(a,t,s,()->{
            var exact=HunterPrimaryDamage.current(a,t,s);
            need(HunterPrimaryDamage.defer(exact,()->marked[0]++));
            HunterPrimaryDamage.noticeAfterStage(other,other);
            return true;
        }));
        need(marked[0]==2);
        need(HunterPrimaryDamage.call(a,t,s,()->{
            need(HunterPrimaryDamage.defer(HunterPrimaryDamage.current(a,t,s),()->marked[0]++));
            return HunterPrimaryDamage.call(a,other,s,()->true);
        }));
        need(marked[0]==2);
        System.out.println(tested+" Hunter exact primary invocation/outer-result assertions passed");
    }
}
