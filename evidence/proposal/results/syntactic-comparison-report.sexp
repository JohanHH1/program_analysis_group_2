(analysis-summary
  :config (analysis-config
    :cmd (syntactic-treesitter-b)
    :analysis (analysis-info
      :name syntaxer
      :version 1.0
      :group "super duper cool gruppen"
      :tags (syntactic python)
      :system Linux-7.0.0-38-generic-x86_64-with-glibc2.39
    )
    :experiments (
      :"jpamb.cases.Arrays.arrayContent:()V" ()
      :"jpamb.cases.Arrays.arrayContentAboveMinus13:()V" ()
      :"jpamb.cases.Arrays.arrayInBounds:()V" ()
      :"jpamb.cases.Arrays.arrayIsNull:()V" ()
      :"jpamb.cases.Arrays.arrayIsNullLength:()V" ()
      :"jpamb.cases.Arrays.arrayLength:()V" ()
      :"jpamb.cases.Arrays.arrayNotEmpty:([I)V" ()
      :"jpamb.cases.Arrays.arrayOutOfBounds:()V" ()
      :"jpamb.cases.Arrays.arraySometimesNull:(I)V" ()
      :"jpamb.cases.Arrays.arraySpellsHello:([C)V" ()
      :"jpamb.cases.Arrays.arraySumIsLarge:([I)V" ()
      :"jpamb.cases.Arrays.binarySearch:(I)V" ()
      :"jpamb.cases.Arrays.getElement:([II)I" ()
      :"jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I" ()
      :"jpamb.cases.Arrays.getElementAtInputIndex:(I)I" ()
      :"jpamb.cases.Arrays.safeExample:(I)I" ()
      :"jpamb.cases.Arrays.unsafeExample:(I)I" ()
      :"jpamb.cases.Arrays.varOutOfBounds:(I)I" ()
      :"jpamb.cases.Calls.allPrimesArePositive:(I)V" ()
      :"jpamb.cases.Calls.callsAssertFalse:()V" ()
      :"jpamb.cases.Calls.callsAssertFib:(I)V" ()
      :"jpamb.cases.Calls.callsAssertIf:(Z)V" ()
      :"jpamb.cases.Calls.callsAssertIfWithTrue:()V" ()
      :"jpamb.cases.Calls.callsAssertTrue:()V" ()
      :"jpamb.cases.Dependent.badNormalizedDistance:(II)I" ()
      :"jpamb.cases.Dependent.divisionLoop:(I)V" ()
      :"jpamb.cases.Dependent.normalizedDistance:(II)I" ()
      :"jpamb.cases.Dependent.safeDivByN:(I)I" ()
      :"jpamb.cases.Loops.forever:()V" ()
      :"jpamb.cases.Loops.neverAsserts:()V" ()
      :"jpamb.cases.Loops.neverDivides:()I" ()
      :"jpamb.cases.Loops.terminates:()V" ()
      :"jpamb.cases.Simple.assertBoolean:(Z)V" ()
      :"jpamb.cases.Simple.assertFalse:()V" ()
      :"jpamb.cases.Simple.assertInteger:(I)V" ()
      :"jpamb.cases.Simple.assertPositive:(I)V" ()
      :"jpamb.cases.Simple.assertTrue:()V" ()
      :"jpamb.cases.Simple.checkBeforeAssert:(I)V" ()
      :"jpamb.cases.Simple.checkBeforeDivideByN:(I)I" ()
      :"jpamb.cases.Simple.checkBeforeDivideByN2:(I)I" ()
      :"jpamb.cases.Simple.divideByN:(I)I" ()
      :"jpamb.cases.Simple.divideByNMinus10054203:(I)I" ()
      :"jpamb.cases.Simple.divideByZero:()I" ()
      :"jpamb.cases.Simple.divideZeroByZero:(II)I" ()
      :"jpamb.cases.Simple.doNothing:()V" ()
      :"jpamb.cases.Simple.earlyReturn:()I" ()
      :"jpamb.cases.Simple.justAdd:(II)I" ()
      :"jpamb.cases.Simple.justMulitply:(II)I" ()
      :"jpamb.cases.Simple.justReturn:()I" ()
      :"jpamb.cases.Simple.justReturnNothing:()V" ()
      :"jpamb.cases.Simple.multiError:(Z)I" ()
      :"jpamb.cases.Strings.sayHello:(Ljava/lang/String;)V" ()
      :"jpamb.cases.Tricky.collatz:(I)V" ()
    )
    :iterations 3
    :timeout 5.0
  )
  :results (
    :"jpamb.cases.Arrays.arrayContent:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222313315
          :relative 1.4267512274752234
        )
        :calibrates (8732851 7910633)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218130642
          :relative 1.4815261945300873
        )
        :calibrates (8136578 6258714)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 235030253
          :relative 1.4814118090969157
        )
        :calibrates (6663017 8851632)
      ))
    :"jpamb.cases.Arrays.arrayContentAboveMinus13:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225290337
          :relative 1.4880531746896235
        )
        :calibrates (6280494 8365518)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221205995
          :relative 1.5234380806976164
        )
        :calibrates (6810737 6444540)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 261809412
          :relative 1.5593738670828863
        )
        :calibrates (6482749 7959718)
      ))
    :"jpamb.cases.Arrays.arrayInBounds:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 234737211
          :relative 1.5341123349541728
        )
        :calibrates (6337663 7386934)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225390878
          :relative 1.3954521716945638
        )
        :calibrates (8476686 9658172)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220558560
          :relative 1.510700351259272
        )
        :calibrates (6324124 7285733)
      ))
    :"jpamb.cases.Arrays.arrayIsNull:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 228719030
          :relative 1.4894711986848916
        )
        :calibrates (6728712 8091728)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 227570590
          :relative 1.5517929394039371
        )
        :calibrates (6486144 6288629)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 216978074
          :relative 1.4548919672598086
        )
        :calibrates (6402851 8822029)
      ))
    :"jpamb.cases.Arrays.arrayIsNullLength:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219060675
          :relative 1.444937595184891
        )
        :calibrates (6558254 9169142)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218385583
          :relative 1.446371817088127
        )
        :calibrates (8986581 6640654)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 232687857
          :relative 1.5596883381102398
        )
        :calibrates (6268794 6557919)
      ))
    :"jpamb.cases.Arrays.arrayLength:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 278666234
          :relative 1.5289019582852779
        )
        :calibrates (7701954 8787732)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 226330205
          :relative 1.4946965141572828
        )
        :calibrates (7790653 6699601)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 217969969
          :relative 1.482903310799529
        )
        :calibrates (7403457 6935691)
      ))
    :"jpamb.cases.Arrays.arrayNotEmpty:([I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 228347150
          :relative 1.4282207165009893
        )
        :calibrates (10706360 6331101)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222574976
          :relative 1.5295485768517054
        )
        :calibrates (6330392 6820577)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 215433844
          :relative 1.4850979252048178
        )
        :calibrates (7893461 6207412)
      ))
    :"jpamb.cases.Arrays.arrayOutOfBounds:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225303864
          :relative 1.3953305548621284
        )
        :calibrates (9433063 8699871)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218743344
          :relative 1.4991925882100068
        )
        :calibrates (7646101 6214187)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222740077
          :relative 1.4734160294030598
        )
        :calibrates (7952541 7024028)
      ))
    :"jpamb.cases.Arrays.arraySometimesNull:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219984745
          :relative 1.4322191218136213
        )
        :calibrates (7345566 8917538)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 215585038
          :relative 1.5035869011807326
        )
        :calibrates (6199500 7323147)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224220697
          :relative 1.4467104589961837
        )
        :calibrates (7368006 8664272)
      ))
    :"jpamb.cases.Arrays.arraySpellsHello:([C)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 197457709
          :relative 1.4605431555100363
        )
        :calibrates (6815951 6860107)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 214392773
          :relative 1.501226121030848
        )
        :calibrates (6733491 6787671)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225903186
          :relative 1.5248094894908506
        )
        :calibrates (7088491 6405576)
      ))
    :"jpamb.cases.Arrays.arraySumIsLarge:([I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 318384924
          :relative 1.70560928830026
        )
        :calibrates (6234115 6308070)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 213539344
          :relative 1.4468351324567048
        )
        :calibrates (8788222 6475933)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 259633220
          :relative 1.5145740535145236
        )
        :calibrates (7732498 8146248)
      ))
    :"jpamb.cases.Arrays.binarySearch:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 223561164
          :relative 1.4715312151556572
        )
        :calibrates (7880732 7216424)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 247180575
          :relative 1.4584589778816521
        )
        :calibrates (8134257 9067997)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 228831628
          :relative 1.5545580255967621
        )
        :calibrates (6493382 6270654)
      ))
    :"jpamb.cases.Arrays.getElement:([II)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 216943858
          :relative 1.472681363475977
        )
        :calibrates (7705711 6905829)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 318882326
          :relative 1.5237351644618145
        )
        :calibrates (11454791 7640456)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 247656870
          :relative 1.4672331384914075
        )
        :calibrates (10698606 6192078)
      ))
    :"jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 292490613
          :relative 1.5300783660400632
        )
        :calibrates (7019451 10241454)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 241611830
          :relative 1.5178415142760222
        )
        :calibrates (7470866 7194965)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 242437245
          :relative 1.4249334663477005
        )
        :calibrates (9827814 8398375)
      ))
    :"jpamb.cases.Arrays.getElementAtInputIndex:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 376913830
          :relative 1.5677102443243986
        )
        :calibrates (10953779 9443011)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 242238791
          :relative 1.542482964460777
        )
        :calibrates (7294247 6598583)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 287522733
          :relative 1.5522420535575887
        )
        :calibrates (8316223 7807307)
      ))
    :"jpamb.cases.Arrays.safeExample:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 385315552
          :relative 1.3753845627641417
        )
        :calibrates (11835194 20633287)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 228472710
          :relative 1.510200892207285
        )
        :calibrates (7157993 6956440)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 284034647
          :relative 1.5208004579564147
        )
        :calibrates (9135418 7988410)
      ))
    :"jpamb.cases.Arrays.unsafeExample:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 314678810
          :relative 1.531485398133577
        )
        :calibrates (11278934 7231308)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225359093
          :relative 1.5060511194841062
        )
        :calibrates (7008391 7047357)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 239392337
          :relative 1.3253154794453441
        )
        :calibrates (11539236 11098071)
      ))
    :"jpamb.cases.Arrays.varOutOfBounds:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 259853491
          :relative 1.5148041140153825
        )
        :calibrates (8911495 6972306)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 247882739
          :relative 1.4915980384908503
        )
        :calibrates (6859688 9124046)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" maybe
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 311387632
          :relative 1.4914606428243604
        )
        :calibrates (8294155 11790793)
      ))
    :"jpamb.cases.Calls.allPrimesArePositive:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 241833505
          :relative 1.5040487599132142
        )
        :calibrates (7337347 7815621)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 223067645
          :relative 1.4218340999696804
        )
        :calibrates (9075677 7814433)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 259259925
          :relative 1.484264838464556
        )
        :calibrates (9004697 7997324)
      ))
    :"jpamb.cases.Calls.callsAssertFalse:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 246265254
          :relative 1.4693168563695085
        )
        :calibrates (8277936 8437445)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224555236
          :relative 1.5221683535071195
        )
        :calibrates (6749851 6745520)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 230759561
          :relative 1.5266643100718154
        )
        :calibrates (6515212 7210200)
      ))
    :"jpamb.cases.Calls.callsAssertFib:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224496176
          :relative 1.5125578523164624
        )
        :calibrates (6425395 7368315)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 241299193
          :relative 1.4930250319985725
        )
        :calibrates (8441035 7067145)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 240910406
          :relative 1.1622395756070394
        )
        :calibrates (9192297 23970105)
      ))
    :"jpamb.cases.Calls.callsAssertIf:(Z)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224636390
          :relative 1.4168067906524264
        )
        :calibrates (8370799 8836128)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 234234756
          :relative 1.508216131832973
        )
        :calibrates (7344525 7192154)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 282858181
          :relative 1.476588422929973
        )
        :calibrates (12633765 6246597)
      ))
    :"jpamb.cases.Calls.callsAssertIfWithTrue:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218030056
          :relative 1.5253867514849166
        )
        :calibrates (6396670 6609805)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 229665664
          :relative 1.4675927995534128
        )
        :calibrates (7948226 7702456)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 206780579
          :relative 1.50524415401305
        )
        :calibrates (6316558 6604426)
      ))
    :"jpamb.cases.Calls.callsAssertTrue:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 306065446
          :relative 1.6109197524621512
        )
        :calibrates (6725004 8269239)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221870372
          :relative 1.488063706865801
        )
        :calibrates (7638782 6784550)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225356647
          :relative 1.4176374989906801
        )
        :calibrates (6526878 10702233)
      ))
    :"jpamb.cases.Dependent.badNormalizedDistance:(II)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 229743026
          :relative 1.53537416498133
        )
        :calibrates (6859575 6534051)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222821217
          :relative 1.494826355967946
        )
        :calibrates (7181850 7079485)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 238265224
          :relative 1.5151910393994903
        )
        :calibrates (7252032 7299195)
      ))
    :"jpamb.cases.Dependent.divisionLoop:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219707575
          :relative 1.494627077028933
        )
        :calibrates (7350088 6718417)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 365462147
          :relative 1.5741356578094081
        )
        :calibrates (6256232 13230398)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 227701226
          :relative 1.4671975388314111
        )
        :calibrates (8224773 7306170)
      ))
    :"jpamb.cases.Dependent.normalizedDistance:(II)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219336607
          :relative 1.5351403372477717
        )
        :calibrates (6192353 6601483)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 251429380
          :relative 1.414969632560015
        )
        :calibrates (12667213 6673674)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 223324595
          :relative 1.4456934519779376
        )
        :calibrates (6357095 9648547)
      ))
    :"jpamb.cases.Dependent.safeDivByN:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218962317
          :relative 1.4830025032962104
        )
        :calibrates (7982557 6418583)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224834874
          :relative 1.472276466221388
        )
        :calibrates (8046072 7111066)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 226035726
          :relative 1.5210353956700462
        )
        :calibrates (6595720 7024110)
      ))
    :"jpamb.cases.Loops.forever:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 226569671
          :relative 1.5367930597969237
        )
        :calibrates (6260471 6905070)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 251696640
          :relative 1.5032033539944736
        )
        :calibrates (6630939 9170770)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225836461
          :relative 1.454676380754479
        )
        :calibrates (8243405 7610917)
      ))
    :"jpamb.cases.Loops.neverAsserts:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219271788
          :relative 1.4543442286219446
        )
        :calibrates (8407030 6998212)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 245839583
          :relative 1.4643168509740494
        )
        :calibrates (10531554 6348155)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225943884
          :relative 1.5408316428142503
        )
        :calibrates (6309231 6698422)
      ))
    :"jpamb.cases.Loops.neverDivides:()I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 214072710
          :relative 1.5124217197792102
        )
        :calibrates (6224538 6932847)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222778418
          :relative 1.4066515743628565
        )
        :calibrates (8255214 9213122)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218299596
          :relative 1.4390960638949353
        )
        :calibrates (8202338 7682649)
      ))
    :"jpamb.cases.Loops.terminates:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 211492883
          :relative 1.4981691624808064
        )
        :calibrates (6577758 6854734)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 295862509
          :relative 1.6117116715889108
        )
        :calibrates (8276085 6191907)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 213891564
          :relative 1.45664933688581
        )
        :calibrates (8670100 6277598)
      ))
    :"jpamb.cases.Simple.assertBoolean:(Z)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 216156758
          :relative 1.4682346807227997
        )
        :calibrates (6361802 8346554)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224223524
          :relative 1.45150153696605
        )
        :calibrates (8094124 7762460)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221215095
          :relative 1.5309127375086902
        )
        :calibrates (6744207 6285421)
      ))
    :"jpamb.cases.Simple.assertFalse:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 244600893
          :relative 1.561367559263774
        )
        :calibrates (7136607 6294768)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 239041585
          :relative 1.4865706293194825
        )
        :calibrates (8719735 6873378)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 209158634
          :relative 1.4726696437946174
        )
        :calibrates (7436641 6650931)
      ))
    :"jpamb.cases.Simple.assertInteger:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220566932
          :relative 1.493481198193663
        )
        :calibrates (7370591 6790255)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224716238
          :relative 1.5287832271150261
        )
        :calibrates (6684763 6616143)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220169685
          :relative 1.4641128364678835
        )
        :calibrates (7255800 7868479)
      ))
    :"jpamb.cases.Simple.assertPositive:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222938328
          :relative 1.423267457866884
        )
        :calibrates (9228301 7596397)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 228743513
          :relative 1.4092778864676567
        )
        :calibrates (8318026 9509903)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 216113852
          :relative 1.5150113272294743
        )
        :calibrates (6418715 6785156)
      ))
    :"jpamb.cases.Simple.assertTrue:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 216390660
          :relative 1.4767266685927232
        )
        :calibrates (6623072 7816085)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 230218010
          :relative 1.5466255008158605
        )
        :calibrates (6538651 6539423)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 230989804
          :relative 1.4448886861406334
        )
        :calibrates (8432085 8153627)
      ))
    :"jpamb.cases.Simple.checkBeforeAssert:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221874909
          :relative 1.4114160686852144
        )
        :calibrates (10584757 6622915)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 241068351
          :relative 1.4420907800517873
        )
        :calibrates (9943066 7478188)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 284781425
          :relative 1.4974208763240706
        )
        :calibrates (9220620 8897819)
      ))
    :"jpamb.cases.Simple.checkBeforeDivideByN:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 217780339
          :relative 1.511532583789923
        )
        :calibrates (6337669 7075027)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222133125
          :relative 1.5304129381771876
        )
        :calibrates (6333444 6765322)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 285101406
          :relative 1.5983062888907176
        )
        :calibrates (7269703 7109111)
      ))
    :"jpamb.cases.Simple.checkBeforeDivideByN2:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 229143612
          :relative 1.551439088798408
        )
        :calibrates (6207976 6665584)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 227285957
          :relative 1.4844860857032236
        )
        :calibrates (6917204 7980403)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 217817273
          :relative 1.447919313221641
        )
        :calibrates (7415503 8115625)
      ))
    :"jpamb.cases.Simple.divideByN:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222745823
          :relative 1.4326570035000086
        )
        :calibrates (7359554 9091077)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222259503
          :relative 1.4398971291807066
        )
        :calibrates (7743629 8399704)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219297736
          :relative 1.484686353689569
        )
        :calibrates (6413061 7954326)
      ))
    :"jpamb.cases.Simple.divideByNMinus10054203:(I)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 227183787
          :relative 1.541875065267007
        )
        :calibrates (6312882 6734767)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220280047
          :relative 1.5184190868411076
        )
        :calibrates (6257350 7095872)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222580366
          :relative 1.4645315063791895
        )
        :calibrates (7111333 8163812)
      ))
    :"jpamb.cases.Simple.divideByZero:()I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221947715
          :relative 1.400684190914834
        )
        :calibrates (8923235 8720742)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221647489
          :relative 1.4811923774167097
        )
        :calibrates (6462794 8175836)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218173655
          :relative 1.5028450911302287
        )
        :calibrates (6845998 6862416)
      ))
    :"jpamb.cases.Simple.divideZeroByZero:(II)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225626441
          :relative 1.5090367237486182
        )
        :calibrates (6264149 7711863)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218115072
          :relative 1.5254492251137186
        )
        :calibrates (6460044 6549631)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 218867831
          :relative 1.5236078798106243
        )
        :calibrates (6199219 6910822)
      ))
    :"jpamb.cases.Simple.doNothing:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 285312928
          :relative 1.6078407804321968
        )
        :calibrates (7264301 6812717)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 214229496
          :relative 1.515498754796804
        )
        :calibrates (6327693 6746368)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 231652430
          :relative 1.5137961414673133
        )
        :calibrates (6191163 8001723)
      ))
    :"jpamb.cases.Simple.earlyReturn:()I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 215431559
          :relative 1.4160376457386734
        )
        :calibrates (8817272 7713825)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221075741
          :relative 1.4221196141420434
        )
        :calibrates (8343543 8384744)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220887716
          :relative 1.4770393258488843
        )
        :calibrates (7588730 7139896)
      ))
    :"jpamb.cases.Simple.justAdd:(II)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219494757
          :relative 1.4671075588332334
        )
        :calibrates (7519429 7454873)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221498170
          :relative 1.5319463222205478
        )
        :calibrates (6238417 6776872)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 224350560
          :relative 1.5508800418219826
        )
        :calibrates (6193735 6426781)
      ))
    :"jpamb.cases.Simple.justMulitply:(II)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 219110555
          :relative 1.490525314043157
        )
        :calibrates (7343590 6819825)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 227022244
          :relative 1.4839179980356323
        )
        :calibrates (7991297 6908502)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 223220991
          :relative 1.3920924272574624
        )
        :calibrates (10438432 7661319)
      ))
    :"jpamb.cases.Simple.justReturn:()I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222343944
          :relative 1.5079060916205416
        )
        :calibrates (7560694 6247892)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 216471032
          :relative 1.4856349798592516
        )
        :calibrates (7753910 6397340)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 217177805
          :relative 1.4896881604299113
        )
        :calibrates (7104281 6961287)
      ))
    :"jpamb.cases.Simple.justReturnNothing:()V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 223514052
          :relative 1.4916601476285285
        )
        :calibrates (7113013 7297342)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220825226
          :relative 1.4536831708262234
        )
        :calibrates (7849711 7688303)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" not-found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 213811817
          :relative 1.4816604065708807
        )
        :calibrates (6549246 7556670)
      ))
    :"jpamb.cases.Simple.multiError:(Z)I" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220279929
          :relative 1.5254575514524422
        )
        :calibrates (6202376 6936172)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 225700765
          :relative 1.4155609471653983
        )
        :calibrates (7341597 9996526)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 220102610
          :relative 1.4971618473535313
        )
        :calibrates (7518063 6493718)
      ))
    :"jpamb.cases.Strings.sayHello:(Ljava/lang/String;)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 212104149
          :relative 1.523683733500395
        )
        :calibrates (6295142 6407540)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 298148583
          :relative 1.4172119497248132
        )
        :calibrates (6796505 16020088)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 222939365
          :relative 1.4446031520300093
        )
        :calibrates (8228758 7789438)
      ))
    :"jpamb.cases.Tricky.collatz:(I)V" ((analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 214128926
          :relative 1.4281682401955798
        )
        :calibrates (9784508 6194032)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 252547859
          :relative 1.2019696877355563
        )
        :calibrates (23744638 7980535)
      ) (analysis-result
        :response (response
          :predictions (
            :"out of bounds" not-found
            :"assertion error" found
            :* skip
            :"divide by zero" skip
            :"null pointer" skip
            :ok skip
          )
        )
        :duration (duration
          :absolute 221398191
          :relative 1.495663167169877
        )
        :calibrates (6348432 7794547)
      ))
  )
)