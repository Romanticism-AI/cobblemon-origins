package origins.population.signed;
/** Exact current staged combined map proof, never automatic migration or approval. */
final class SignedPopulationCurrentMap {
    static final String ARCHIVE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    private SignedPopulationCurrentMap(){}
    static String localPin(SignedPopulationSite site){
        if(site==null)return null;
        return switch(site){
            case RUSHWATER_F059 -> "276c7e039bb76a6d43912e0b763a7049880fb72bafacb878a3f1236044905318 4b97c74b7465d0909c605818e0bee207c81ec9dec6a2d33a4183f00649e476ff";
            case FROSTPINE_F028 -> "3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f dcd02225da0dfc574cdfe58cb2594b5bae2cd6709c6f6bb0297a04889c9931b6";
            case EMBER_F078 -> "dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7 a8fa9f51ba50103885cbc1a45d5bddfa793791b3d9a47e5f2e316ed75da927f9";
            case ICEWASH_F008 -> "70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9 2ce51ec736956fd445eb70b25d3e802ec47b2974c699eb812c9c5bf639258463";
            case REEDLOCK_WEEDLE_F062 -> "082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf 215f76102aa2ffc1522cfec8b7d7a1782356c26ee5d23ab597718d44665c551d";
            case EAST_HOLLOW_CLEFFA_F011 -> "3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f 3f23bb8e9fde21a1272e15862c14d19d6e860dec9c17c04eb62b49eb193d8571";
            case FROSTPINE_CHINGLING_F010 -> "3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f b438b0a3db22038618a1d201e8f2cde0b22e9c784bdfcf0e0e22e4712fecdfb1";
            case HANGINGWATER_HOOTHOOT_F013 -> "70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9 a6941931bd7c652e5e7a98af535f0b36dc07a0ff47970beed442a08808a74850";
            case MORAINE_STARLY_F027,LEEGRASS_PIDGEY_F004,SPLITWEIR_RATTATA_F006 -> null;
            case QUARRY_CHARMANDER_F065,KILNWARD_BAGON_F064,FULGAR_MACHOP_F046 -> null;
            case WHITEOUT_VANILLITE_F030 -> null;
        };
    }
}
