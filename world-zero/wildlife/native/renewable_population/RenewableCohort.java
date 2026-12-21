package origins.nativeproof;
import java.util.*;
/** Exact 14 authored 31db slots and candidate policy, no live authority. */
final class RenewableCohort {
    static final String ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    static final String POLICY="2cad6d3872ce3c7d3f661bef9149b0d6cd4a4bfa136c8615d71c1970d10de1d4";
    record Slot(String slot,String family,String species,String realm,int level,String region,String witness){}
    static final List<Slot> SLOTS=List.of(
        new Slot("leegrass-moss-seam/bed-01","F004","cobblemon:pidgey","Zapdos",2,"1ceb4123cdc3f199a30c55bcfb20c1f1124e36e42bdef57f86631d9e595ced37","b4c874da92cc19f425796c30496c31dafc937dc31ea56e2be613480e3afb37c1"),
        new Slot("splitweir-silt-verge/bed-01","F006","cobblemon:rattata","Moltres",1,"dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7","a452753f3b0314a001d0e747b1681a59ef2ee1b3e30f6029821845ffdffe3269"),
        new Slot("frostpine-echo-ledge/bed-01","F010","cobblemon:chingling","Articuno",2,"3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f","b438b0a3db22038618a1d201e8f2cde0b22e9c784bdfcf0e0e22e4712fecdfb1"),
        new Slot("east-hollow-calcite/bed-01","F011","cobblemon:cleffa","Articuno",1,"3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f","3f23bb8e9fde21a1272e15862c14d19d6e860dec9c17c04eb62b49eb193d8571"),
        new Slot("hangingwater-dry-receiver/bed-01","F013","cobblemon:hoothoot","Articuno",4,"5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c","a6941931bd7c652e5e7a98af535f0b36dc07a0ff47970beed442a08808a74850"),
        new Slot("rushwater-flats/bed-01","F059","cobblemon:spearow","Zapdos",2,"276c7e039bb76a6d43912e0b763a7049880fb72bafacb878a3f1236044905318","4b97c74b7465d0909c605818e0bee207c81ec9dec6a2d33a4183f00649e476ff"),
        new Slot("frostpine-hollow/bed-01","F028","cobblemon:swinub","Articuno",3,"3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f","dcd02225da0dfc574cdfe58cb2594b5bae2cd6709c6f6bb0297a04889c9931b6"),
        new Slot("ember-scrape/bed-01","F078","cobblemon:numel","Moltres",2,"dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7","a8fa9f51ba50103885cbc1a45d5bddfa793791b3d9a47e5f2e316ed75da927f9"),
        new Slot("split-ice-wash/bed-01","F008","cobblemon:bergmite","Articuno",6,"5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c","2ce51ec736956fd445eb70b25d3e802ec47b2974c699eb812c9c5bf639258463"),
        new Slot("reedlock-fen-floodgate/bed-01","F062","cobblemon:weedle","Zapdos",3,"082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf","215f76102aa2ffc1522cfec8b7d7a1782356c26ee5d23ab597718d44665c551d"),
        new Slot("quarry-warm-lee/bed-01","F065","cobblemon:charmander","Moltres",4,"21957604daba490af02eaea63c271bb9684c59eabd483db002ad73eb0c91c99f","8b8f0d2332028790fa3b26e516282d2218db8b7c411674c38288d98d469f305d"),
        new Slot("kilnward-rise/bed-01","F064","cobblemon:bagon","Moltres",9,"c7c19317583c6d77171584e471c1ca915406d463343e954da241c34ecd6344a3","ec08dc8b95b34f4906d31086b33a2fb055e7040cf19e496b6ca91671be51fc41"),
        new Slot("whiteout-frozen-seep/bed-01","F030","cobblemon:vanillite","Articuno",8,"c71395733b7eb09b26cfec77f5db79b6eefa5a7ad75f16bc2eb4f0871b13d482","8f004e84fce7c0b0f139dbbc5306c0fc0a09b60702c600ad42288464a5284eb2"),
        new Slot("fulgar-training-terrace/bed-01","F046","cobblemon:machop","Zapdos",5,"ebd952809dd7d21babaee4966125c87aafdbadd6866abdc23480630ceaa6c28e","83210d2ee34337d3dfa8f8bced5188bdcf742385b3593024ac22ba0b221bece4")    );
    static Slot exact(String slot){return SLOTS.stream().filter(s->s.slot().equals(slot)).findFirst().orElse(null);}
    private RenewableCohort(){}
}
