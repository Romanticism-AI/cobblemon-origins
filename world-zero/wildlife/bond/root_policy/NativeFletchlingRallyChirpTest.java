package origins.partybond.root;
import static origins.partybond.root.NativeFletchlingRallyChirp.*;
final class NativeFletchlingRallyChirpTest{
    public static void main(String[] args)throws Exception{
        var c=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        if(c.cast(new Object(),1,Step.AIM)!=State.OFF||c.advance(1)||c.due(new Object())!=-1||CAST!=4||CD!=240||LIFE!=60)throw new AssertionError();
        System.out.println("PASS F042 closed native Rally Chirp 4t/240t/60t, no voluntary movement or Gale Wings grant");
    }
}
