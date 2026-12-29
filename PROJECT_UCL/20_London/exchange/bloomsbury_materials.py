"""Static core glTF factors for close architectural views and the theatre.

The original shaders remain in Blender. Constant values follow the Principled
BSDF inputs. Spatial fields use a representative middle value. Transparent
mixes become BLEND and emissive factors are bounded in linear display RGB.
"""
FINISH={}
def group(keys,metal,rough,alpha=1.,glow=None):
    for key in keys.split():
        if key in FINISH:raise ValueError('Duplicate material profile: '+key)
        FINISH[key]=metal,rough,alpha,glow

# Wilkins. Use the existing Georgian pane surrogate for all three glass keys.
# Keep the oxide on the weathered copper less metallic than a worked zinc roof.
group('wcGlass wcGlass2 wcSheet',0.,.152,.43)
group('wcIron wcFrame wcGold',.582,.322)
group('wcWood wcWorn wcPolish',0.,.352)
group('wcPutty wcPaint',0.,.391)
group('wcMint wcTab wcRoof wcRoofLight wcSage wcOldSheet wcWashedSheet wcCopper',.121,.487)
group('wcMalachite wcOxide wcSeam',.273,.487)
group('wcRain wcApron wcRoofLead wcGutter wcHatch wcSteel wcZinc',.484,.459)
group('wcPortland wcLight wcShell wcRepair wcAsh wcRecess wcCove wcBed wcDrip wcCast wcLeaf wcCarve wcShale wcBrow',0.,.647)
group('wcShade wcWarm wcOpen wcShadow wcBacking wcSlate wcLinen wcBone wcBoard wcType wcBlue',0.,.738)

# Flaxman and Donaldson.
group('gcMirror',.955,.057)
group('gcGilt gcSteel gcBrass',.82,.273)
group('gcInk',.629,.273)
group('gcMesh',.82,.408)
group('gcStucco gcPutty gcPearl gcMarl gcTorus gcRim gcSlot',0.,.71)
group('gcBaize gcCarmine gcBlack',0.,.566)
group('gcSky',0.,.263,glow=.78)
group('gcTask',0.,.263,glow=.92)

# Gordon Street sign and canopy. A blue edge and a substantially dimmer
# transparent laminate avoid turning the whole canopy into a flat luminous box.
group('btCase',0.,.199)
group('btSide',0.,.199,glow=(.031,.121,1.))
group('btLens',.869,.207)
group('btFrost',0.,.641,.35)
group('btCanopyMain btCanopySide',.741,.111,.22,(.0023,.0192,.2))
group('btLEDstrip',0.,.368,glow=(.026,.258,.982))
group('btLight btOpal btBatten',0.,.368,glow=.92)
group('btDrip btChase btBronze btLouvre btTerne btBaffle',.773,.355)
group('btVeneer btSplit btBlack btRubber btAir btFilter',0.,.368)

# Recital set. Closed piano lacquer, ebony, spruce, stringing and drapes.
group('pianoforte pianoBlack pianoBezel',0.,.166)
group('pianoKey',0.,.267)
group('pianoMatte pianoProp',0.,.456)
group('pianoGold pianoBronze pianoPin pianoWire pianoBass rigGold',.932,.184)
group('rigScrew',.932,.327)
group('pianoBridge pianoLiner pianoCedar',0.,.321)
group('rigVelour rigWing rigBlack rigSilk rigWine pianoFelt pianoLace',0.,.768)
group('pianoBench',0.,.432)
group('rigWarm rigCool',0.,.52,glow=.98)
group('rigGel',.422,.208)
group('weDance rigDeck',0.,.337)
group('pianoTyre pianoThread rigBody rigTape rigScuff rigChoke',0.,.52)

# The Huntley. Remain untarnished on silver; distinguish enamel, polished
# leather, cast iron and hand-planed stock even without procedural grain.
group('htNickel htGold htSilver',.91,.178)
group('htIron',.654,.387)
group('htBlack htBurnish htMantel htCopper htOxide htBrass htRim',.654,.255)
group('htCeramic htIris htRuby htLeaf htMint htCream htIvory htPot htTeal htRed',0.,.247)
group('htLeather htPanel htBuff htPipe htThread htSeam',0.,.368)
group('htCase htAsh htHoney htEnd htOak htSap htBeech htDarkWood htBoard htFloor htPale',0.,.398)
group('htSmoke htPigment',0.,.731)
group('htNavy',0.,.457)
group('htFlax',0.,.682,glow=.35)
group('htLamp htRice',0.,.317,glow=.94)
group('htRail htPlaster htCarbon htAshes htWeb htBlue htLightBlue htSash htFilm htHearth htWire',0.,.586)

# Student Centre.
group('fcSilver',.716,.284)
group('fcNickel fcGlint',.716,.352)
group('fcHandrail fcBrass',.531,.284)
group('fcGun fcSilverGold fcDark',.531,.352)
group('fcBar fcLED',0.,.278,glow=.94)
group('fcExit',0.,.378,glow=.74)
group('fcFlax',0.,.743,glow=.137)
group('fcOak fcEdge fcSeat fcEnd fcBoard fcStudio',0.,.398)
group('fcHand',0.,.286)
group('fcStone fcFossil fcDove fcIvory fcLime fcPore fcCut',0.,.457)
group('fcWall fcGrit',0.,.619)
group('fcBlack fcWine fcGraphite fcRusset fcRed fcMoss fcSage fcFelt',0.,.77)
group('fcBlue',0.,.279)
group('fcPaste fcShadow fcVein fcMembrane fcShell fcCurry fcInk fcBanner fcRib',0.,.576)

# The Huntley, no. 23 Gower Place. The glazed lower sash uses a diffuse
# privacy finish. Do not treat the solid painted attic surround as a pane.
group('ubEtch',0.,.476,.429)
group('ubBrick ubClay ubHigh ubAsh ubDark ubDust ubSlate',.016,.562)
group('ubGlaze ubCanary',0.,.436)
group('suLead suBlack suSteel suAl suBrass suSilver',.667,.302)
group('suGlass',.802,.157)
group('suMirror',1.,.052)
group('suTile',0.,.272)
group('suTangerine',0.,.397)
group('suTobacco suLeather suJade suCloth suScarlet',.016,.616)
group('suElm suBrown suOak suBirch suBeech suAsh suToffee suBelt',.016,.302)
group('suPlaster suSlate suCloud suLimestone suCut suLime suGrey suPale',.016,.562)
group('suWhiteLamp suOpal suGoldLamp suPinkLamp suBlueLamp suTV suGreyLamp',0.,.438,glow=.936)
group('suSky',0.,.431,glow=.884)
group('suPaper suPearl suCoal suDark suNavy suIndigo suBlue suBlueGrey suPurple suRusset suGold suMango suUcl suLilac suTeal suCitrus suGrass suOlive suAmber suWine suCream suViolet',0.,.498)

# Red concert shells, original brass, stage and auditorium interior.
group('weBurgundy wePoppy weRose weCherry weRuby weCarpet weBlackBox weMask',0.,.742)
group('weBronze weBrass weGlass wePassAlloy',.719,.211)
group('weMirror',.983,.066)
group('weTiffany weLetter wePink weBlue weGlow weDay',0.,.405,glow=.94)
group('weRoseGlass',0.,.405,glow=.845)
group('weWear weSlate weWalnut weCedar weTeak weAlder weNearBlack weCharcoal wePlaster weMint weUmber weEspresso weAsh weStone weTile weCream weGreen weRed weIndigo weApricot weFog weGolden weSill weLime weOchre weRib weAged weSpall',0.,.405)
group('wePassIvory wePassStone wePassBlack wePassPearl wePassGrey wePassLine wePassBlue wePassMustard wePassFloor wePassTeal wePassDusk wePassPine wePassOchre wePassBuff wePassUmber wePassBlush wePassLime wePassLeaf',0.,.405)

# Waterhouse. Match the three separate thin-glass surrogates. The ward
# uses a single boundary whereas the lodge has front and back surfaces.
group('clearPaneWHWard',0.,.059,.16)
group('clearPaneWHLodge clearPaneWHDormer',0.,.059,.19)
group('whRedBrick whWardBrick whSmutBrick',0.,.578)
group('whMouldTerracotta whStone',0.,.457)
group('whIron whFilletIron whGalvSteel',.352,.411)
group('whWetLead whOxideLead',.481,.411)
group('whPewterSlate whHazeSlate whWelshSlate whGreySlate whOxideSlate',0.,.497)
group('whLinen',0.,.84)
group('whDeep',0.,.779)

# Gallery furniture, pale casts, painted relief and gilt trim.
group('gcWriting',0.,.462)
group('glCast glRelief glCove glLatex glDome glPutty',0.,.639)
group('glLit glStrip glLavender glLED',0.,.46,glow=.94)
group('glGilt glGalvanized',.89,.274)
group('glTerrazzo glSlate glCeramic',0.,.374)
group('glWax glStone glFloor glScarlet',0.,.283)
group('glStacks',0.,.406)
group('glKatz',0.,.895)
group('glReaders',0.,.527)
group('glMaple glWarmTimber glWalnut glAsh',0.,.361)
group('glTan glScholar glPacifica glFawn glInk glBottle glBlue glBole glBone glCoffin glParchment glPort glGrey glWine glWall glDomeLine glAubergine glUCL glPaper glRose glLake',0.,.639)
group('pCast pFoundry pSink pRub pBloom pLeaf',.714,.435)

# The full pit. pitShield is the four transparent acoustic panels, not
# their metal feet. The keyboard screen and indicator windows are glossy,
# opaque instruments. Retain the glow on their dedicated LED geometry.
group('pitShield',0.,.041,.127)
group('msPewter msPipe msStud msBolt msNickel orPin orPlate orRolled pitGlassFeet orStrip pitWire',.834,.273)
group('pkBlackSteel pkSlateSteel pkChromeSteel pkNickelSteel pkBrushedSteel pkDeepCopper pkBrightCopper pkBellBrass pkPaleBrass pkAntiqueBrass',.834,.273)
group('pkFeltCloth pkLinenCloth pkTolexCloth pkWeaveCloth msPad msFelt msThread orScrim pitFelt orPocket',0.,.781)
group('pkAmberGlass pkScreenGlass',0.,.097)
group('msBulb msWarm orLamp pkMintLED pkAmberLED pkRedLED pitBlue pitTint',0.,.458,glow=.95)
group('orBaffle orLino orDado orGrip orFrame orTape orDeck orOak orShadow orInner orFace orBraid orCable',0.,.458)
group('msEnamel msEbony msBlack msFold msVarnish msCover msLeaf msVellum msCopy msRed msGold msPen msMoss',0.,.458)
group('pitScarlet pitPaper pitBlack pitBack pitRed pitHoney',0.,.458)
group('pkRoseWood pkBlackWood pkMapleWood pkAmberWood pkCherryWood pkWineWood pkMahoganyWood pkSeaWood pkOnyxRubber pkGreyRubber pkVinylRubber pkIvory pkEbony pkPearl pkSkin',0.,.458)

# Instrument varnish and the individual metal alloys use source factors.
for name,m,r in (('psGold',.891,.227),('psLacquer',.841,.225),
                 ('psBell',.884,.196),('psBellShade',.847,.327),
                 ('psCopper',.832,.301),('psNickel',.884,.251),
                 ('psSteel',.849,.298),('psSilver',.917,.194),
                 ('psGun',.698,.341),('psWire',.816,.219)):
    group(name,m,r)
group('psFiddle psCello psFiddleRib psCelloRib psFiddleBack psCelloBack',0.,.327)
group('psEbony psRose psScroll psBow psKeys psGranadilla',0.,.289)
group('psVelvet psRoyal psPiping psCord psWine psLeaf psFelt psSatin',0.,.887)
group('psSeal psRubber psInterior psSlot psPad',0.,.821)
group('psLeather',0.,.607)
group('psPearl psRosin psWax',0.,.243)
group('psBlack',.316,.392)
group('psHair',0.,.476)
group('psBridge psMaple psReed psAmber psEcru',0.,.436)

# The modern outdoor fittings, cast plaques and habitat pockets.
group('qOpal',0.,.174,glow=(1.,.882,.72))
group('qEye qLens qVlightPearl qVstopCoral',.56,.12)
group('qStand qNickel qAnodised qBar qVchromium qVsteelRod qVironGrey',.812,.286)
group('qGraphite qShade qCap qClamp qVvanEnamel qVdelftEnamel qVplumEnamel',.341,.286)
group('qVmica qVinkAlloy qVblackwall qVfoam qVsaddleHide qVsidewall qVrubberGrip qVamberInlay qVnylonSatchel qVvisor qVmossVisor qVthistle',0.,.586)
group('qFoot',.042,.687)
group('qSocket qFlax qWater qRubber qTyre qGuard qLeather qBicycle qRuby qOchre qShell qBell qTape qYellow qLite qBlue qOlive',0.,.586)
group('polSpindle polBrass',.75,.29)
group('polGauge',.75,.43)
group('polPlate polMesh polLiner polHex polDrain polRim polWashed',.46,.43)
group('polIvory polPale polLintel polStain polDarkMortar polFelt polBore polReed polElder polHeart polLeaf polSand polGrain polGrit polGroove polMoss polSprout polFescue polWinter polDeep polMulch polCulm polGravel',0.,.674)

def explicit(key,rgb):
    if key not in FINISH:return None
    metal,rough,a,e=FINISH[key]
    p=dict(baseColorFactor=[*rgb,a],roughnessFactor=rough,metallicFactor=metal)
    m=dict(name=key,pbrMetallicRoughness=p,doubleSided=True)
    if a<1.:m['alphaMode']='BLEND'
    if e is not None:m['emissiveFactor']=list(e) if isinstance(e,tuple) else [v*e for v in rgb]
    return m
