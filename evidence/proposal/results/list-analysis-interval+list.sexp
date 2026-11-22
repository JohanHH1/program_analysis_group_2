(analysis-summary
  :config (analysis-config
    :cmd (static-analysis)
    :analysis (analysis-info
      :name static
      :version 1.0
      :group "super duper cool gruppen"
      :tags (static python IntervalList)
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
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 199159953
          :relative 1.4453593058536107
        )
        :calibrates (7536224 6748528)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 405356352
          :relative 1.7068849613208645
        )
        :calibrates (8012868 7908560)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 238210501
          :relative 1.268013468927737
        )
        :calibrates (11229797 14472825)
      ))
    :"jpamb.cases.Arrays.arrayContentAboveMinus13:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 193153347
          :relative 1.4720297496460402
        )
        :calibrates (6520997 6507745)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 235762534
          :relative 1.4034443925671178
        )
        :calibrates (11443850 7179611)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 358108800
          :relative 1.6023743028869133
        )
        :calibrates (10517227 7375259)
      ))
    :"jpamb.cases.Arrays.arrayInBounds:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 235189903
          :relative 1.555187086719168
        )
        :calibrates (6510334 6589373)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 216157357
          :relative 1.513590596000131
        )
        :calibrates (6650441 6599362)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 300815715
          :relative 1.5794835820757216
        )
        :calibrates (6591216 9252131)
      ))
    :"jpamb.cases.Arrays.arrayIsNull:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 211487029
          :relative 1.4498341845197904
        )
        :calibrates (8419223 6594194)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 240032176
          :relative 1.3458056115386998
        )
        :calibrates (10314523 11337269)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 336674747
          :relative 1.6416385597738952
        )
        :calibrates (6593566 8773890)
      ))
    :"jpamb.cases.Arrays.arrayIsNullLength:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 207750806
          :relative 1.5153950665605285
        )
        :calibrates (6288241 6393464)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 231677151
          :relative 1.504671910002604
        )
        :calibrates (6557338 7938432)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 214518862
          :relative 1.479864820261047
        )
        :calibrates (6451299 7759898)
      ))
    :"jpamb.cases.Arrays.arrayLength:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 229427205
          :relative 1.4008736380690787
        )
        :calibrates (7717935 10512678)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 228774646
          :relative 1.5361221588503224
        )
        :calibrates (6892393 6421827)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 232109935
          :relative 1.5345902752733702
        )
        :calibrates (6324320 7231739)
      ))
    :"jpamb.cases.Arrays.arrayNotEmpty:([I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 222253609
          :relative 1.5319212419360513
        )
        :calibrates (6454864 6605569)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 224795132
          :relative 1.514755197371473
        )
        :calibrates (7164149 6578223)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 222830245
          :relative 1.4223155999691235
        )
        :calibrates (7058984 9794455)
      ))
    :"jpamb.cases.Arrays.arrayOutOfBounds:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 231167779
          :relative 1.4816343435825823
        )
        :calibrates (8189648 7062217)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 230818472
          :relative 1.4652459980352392
        )
        :calibrates (7757375 8057092)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 224959966
          :relative 1.5193765509645825
        )
        :calibrates (7415961 6190923)
      ))
    :"jpamb.cases.Arrays.arraySometimesNull:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 201179022
          :relative 1.5011997687097838
        )
        :calibrates (6209594 6478983)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 268288016
          :relative 1.5531917590996251
        )
        :calibrates (8720091 6291942)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok no
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 223966739
          :relative 1.5241346203218245
        )
        :calibrates (6549300 6849901)
      ))
    :"jpamb.cases.Arrays.arraySpellsHello:([C)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 241396369
          :relative 1.5166759665212266
        )
        :calibrates (7028921 7663209)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 201403169
          :relative 1.4624877973395758
        )
        :calibrates (7099223 6787779)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 331003410
          :relative 1.554866822782684
        )
        :calibrates (7544936 10905033)
      ))
    :"jpamb.cases.Arrays.arraySumIsLarge:([I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 229596880
          :relative 1.495498341878021
        )
        :calibrates (7680129 6992152)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 204952100
          :relative 1.5022657369020065
        )
        :calibrates (6544285 6350575)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 265778905
          :relative 1.5039035826521896
        )
        :calibrates (8731120 7927803)
      ))
    :"jpamb.cases.Arrays.binarySearch:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 227667072
          :relative 1.5520275474881775
        )
        :calibrates (6504492 6268795)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 221232361
          :relative 1.517932977403087
        )
        :calibrates (7215483 6210487)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 380753113
          :relative 1.6108008048722382
        )
        :calibrates (8208180 10450145)
      ))
    :"jpamb.cases.Arrays.getElement:([II)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 202193898
          :relative 1.5084438139844942
        )
        :calibrates (6236000 6305637)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 251785760
          :relative 1.5582593444882633
        )
        :calibrates (6862895 7062317)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 312622106
          :relative 1.526451916624121
        )
        :calibrates (9348896 9254737)
      ))
    :"jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 235489769
          :relative 1.5437146359073928
        )
        :calibrates (7124868 6342645)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 215328214
          :relative 1.460634678227528
        )
        :calibrates (7673593 7237046)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 339299543
          :relative 1.5598592515064902
        )
        :calibrates (9228815 9467414)
      ))
    :"jpamb.cases.Arrays.getElementAtInputIndex:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 233505937
          :relative 1.5328176114516
        )
        :calibrates (6787486 6905883)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 261743199
          :relative 1.521299919838772
        )
        :calibrates (6571739 9190049)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 425528200
          :relative 1.675704389307041
        )
        :calibrates (10065583 7892251)
      ))
    :"jpamb.cases.Arrays.safeExample:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 241762821
          :relative 1.5119063074645929
        )
        :calibrates (8194108 6682818)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 235272297
          :relative 1.4534829995077059
        )
        :calibrates (6580377 9981814)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 241862564
          :relative 1.5702447810298947
        )
        :calibrates (6418114 6594180)
      ))
    :"jpamb.cases.Arrays.unsafeExample:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 336376219
          :relative 1.6070042165674239
        )
        :calibrates (7065816 9562607)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 217743589
          :relative 1.414586969473695
        )
        :calibrates (8627311 8137104)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 216013765
          :relative 1.5035540504121285
        )
        :calibrates (6281165 7269399)
      ))
    :"jpamb.cases.Arrays.varOutOfBounds:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 226201126
          :relative 1.5547674151316033
        )
        :calibrates (6417248 6193979)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 220225859
          :relative 1.5457316339964022
        )
        :calibrates (6358102 6178120)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 286269182
          :relative 1.5193523756833625
        )
        :calibrates (6261706 11054479)
      ))
    :"jpamb.cases.Calls.allPrimesArePositive:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 278109028
          :relative 1.4666013494524943
        )
        :calibrates (6631209 12363985)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 229783554
          :relative 1.5580014583528259
        )
        :calibrates (6214000 6501911)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" maybe
          )
        )
        :duration (duration
          :absolute 330608458
          :relative 1.5230365066322689
        )
        :calibrates (7988450 11840853)
      ))
    :"jpamb.cases.Calls.callsAssertFalse:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 286957448
          :relative 1.6169166601829932
        )
        :calibrates (7662966 6202384)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 223793327
          :relative 1.4738989040440613
        )
        :calibrates (7197578 7833088)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 219661722
          :relative 1.4287122748359384
        )
        :calibrates (10126273 6244610)
      ))
    :"jpamb.cases.Calls.callsAssertFib:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197557566
          :relative 1.4392775025022442
        )
        :calibrates (6707942 7661707)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 215891268
          :relative 1.437260274461259
        )
        :calibrates (7621836 8154451)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 248407166
          :relative 1.4214407675114338
        )
        :calibrates (7172549 11653247)
      ))
    :"jpamb.cases.Calls.callsAssertIf:(Z)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 204625469
          :relative 1.4903490936349917
        )
        :calibrates (6993029 6239431)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 216830902
          :relative 1.4789731737125815
        )
        :calibrates (7024977 7368907)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 264039028
          :relative 1.4370505421171513
        )
        :calibrates (11154702 8149310)
      ))
    :"jpamb.cases.Calls.callsAssertIfWithTrue:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 193287027
          :relative 1.4920255387243289
        )
        :calibrates (6227281 6223803)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 209748238
          :relative 1.4612259736865048
        )
        :calibrates (7300716 7203770)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 229650438
          :relative 1.3530990811639516
        )
        :calibrates (13491706 6878630)
      ))
    :"jpamb.cases.Calls.callsAssertTrue:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 199422308
          :relative 1.451351242966587
        )
        :calibrates (7926265 6181314)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 193784350
          :relative 1.4752494633898938
        )
        :calibrates (6533744 6441013)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 255547550
          :relative 1.4997962901249082
        )
        :calibrates (6553675 9616154)
      ))
    :"jpamb.cases.Dependent.badNormalizedDistance:(II)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 190823060
          :relative 1.4272267439424353
        )
        :calibrates (7655071 6615262)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 195958748
          :relative 1.4475851318199033
        )
        :calibrates (7678199 6305096)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 211020096
          :relative 1.4548316566504007
        )
        :calibrates (8628178 6180700)
      ))
    :"jpamb.cases.Dependent.divisionLoop:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 192956984
          :relative 1.4669957464230787
        )
        :calibrates (6992182 6175058)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 200011202
          :relative 1.4717605519590036
        )
        :calibrates (6981246 6518443)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197630667
          :relative 1.488825197384192
        )
        :calibrates (6568159 6256893)
      ))
    :"jpamb.cases.Dependent.normalizedDistance:(II)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 203552292
          :relative 1.5141097773004095
        )
        :calibrates (6184607 6277636)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 202561898
          :relative 1.498324057502652
        )
        :calibrates (6345358 6515315)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 207062478
          :relative 1.5056802875821806
        )
        :calibrates (6429636 6495976)
      ))
    :"jpamb.cases.Dependent.safeDivByN:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197095749
          :relative 1.4999529923369832
        )
        :calibrates (6174449 6292330)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 202236178
          :relative 1.412918002284491
        )
        :calibrates (6415422 9215005)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 200375442
          :relative 1.4888780892114386
        )
        :calibrates (6781923 6219665)
      ))
    :"jpamb.cases.Loops.forever:()V" ((analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 191720737
          :relative 1.482184407498408
        )
        :calibrates (6168835 6464403)
      ) (analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 200327750
          :relative 1.4225496363619123
        )
        :calibrates (6318779 8824554)
      ) (analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 196994482
          :relative 1.4354295184408954
        )
        :calibrates (6521224 7934989)
      ))
    :"jpamb.cases.Loops.neverAsserts:()V" ((analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 194079719
          :relative 1.4956921478988776
        )
        :calibrates (6220921 6176119)
      ) (analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 292734271
          :relative 1.6341027585013208
        )
        :calibrates (6440112 7155564)
      ) (analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 191300960
          :relative 1.4678263279215242
        )
        :calibrates (6440574 6588718)
      ))
    :"jpamb.cases.Loops.neverDivides:()I" ((analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 190922431
          :relative 1.426803181520019
        )
        :calibrates (6323949 7967747)
      ) (analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197962391
          :relative 1.4230090566189233
        )
        :calibrates (8228799 6719908)
      ) (analysis-result
        :response (response
          :predictions (
            :* maybe
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197217779
          :relative 1.4081588503801816
        )
        :calibrates (6313609 9096908)
      ))
    :"jpamb.cases.Loops.terminates:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 199354047
          :relative 1.4591073618961368
        )
        :calibrates (7669444 6183679)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 211076873
          :relative 1.4760426923584413
        )
        :calibrates (7174025 6932757)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 213058005
          :relative 1.5177002491318483
        )
        :calibrates (6426612 6510210)
      ))
    :"jpamb.cases.Simple.assertBoolean:(Z)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 186232773
          :relative 1.4386563186942478
        )
        :calibrates (7369611 6195701)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 207672194
          :relative 1.493245745657463
        )
        :calibrates (6825346 6514862)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 218665079
          :relative 1.512698717470773
        )
        :calibrates (6976644 6454429)
      ))
    :"jpamb.cases.Simple.assertFalse:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 195605070
          :relative 1.4517147440789255
        )
        :calibrates (7239517 6586445)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197668869
          :relative 1.4730091493265396
        )
        :calibrates (6585796 6717496)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 219215169
          :relative 1.359080617303154
        )
        :calibrates (8687299 10491437)
      ))
    :"jpamb.cases.Simple.assertInteger:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197526514
          :relative 1.479285449374515
        )
        :calibrates (6229778 6873198)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 217813185
          :relative 1.5178563272952201
        )
        :calibrates (6920881 6299922)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 394576364
          :relative 1.502736683199804
        )
        :calibrates (8691205 16107236)
      ))
    :"jpamb.cases.Simple.assertPositive:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 208440865
          :relative 1.4826843599876391
        )
        :calibrates (7191768 6527423)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 196175170
          :relative 1.428447904576827
        )
        :calibrates (6347551 8281836)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 327640169
          :relative 1.4940789585916707
        )
        :calibrates (13186513 7819720)
      ))
    :"jpamb.cases.Simple.assertTrue:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 214029218
          :relative 1.5124391809310507
        )
        :calibrates (6279257 6874926)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 195030263
          :relative 1.4953245846157786
        )
        :calibrates (6322799 6145506)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 249520008
          :relative 1.5449384369521197
        )
        :calibrates (7811028 6418711)
      ))
    :"jpamb.cases.Simple.checkBeforeAssert:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 202902709
          :relative 1.4871065242778778
        )
        :calibrates (6565530 6653857)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 191100516
          :relative 1.414316280664592
        )
        :calibrates (7867206 6855091)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 197630483
          :relative 1.4616553603377713
        )
        :calibrates (6252751 7400264)
      ))
    :"jpamb.cases.Simple.checkBeforeDivideByN:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 242809107
          :relative 1.5483950390133412
        )
        :calibrates (6932149 6805105)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 210223812
          :relative 1.4917214886218344
        )
        :calibrates (6254380 7297215)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 271619608
          :relative 1.572051894280197
        )
        :calibrates (7254934 7297620)
      ))
    :"jpamb.cases.Simple.checkBeforeDivideByN2:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 231828429
          :relative 1.4460455649431254
        )
        :calibrates (6394962 10206683)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 202403481
          :relative 1.475156300846734
        )
        :calibrates (7387394 6167361)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 194615724
          :relative 1.4881274556444302
        )
        :calibrates (6271099 6378608)
      ))
    :"jpamb.cases.Simple.divideByN:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 223692654
          :relative 1.5252554337761492
        )
        :calibrates (7083058 6265252)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 190718236
          :relative 1.4617700991538125
        )
        :calibrates (6762716 6409296)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 243171141
          :relative 1.4080968693738984
        )
        :calibrates (6538628 12465378)
      ))
    :"jpamb.cases.Simple.divideByNMinus10054203:(I)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 266046156
          :relative 1.561601854804388
        )
        :calibrates (8005844 6595241)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 220005933
          :relative 1.5304109146185736
        )
        :calibrates (6373605 6599785)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 244515569
          :relative 1.518861399938548
        )
        :calibrates (8211801 6595473)
      ))
    :"jpamb.cases.Simple.divideByZero:()I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 220452860
          :relative 1.5095472192684891
        )
        :calibrates (7099565 6539937)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 204344806
          :relative 1.4172330529046504
        )
        :calibrates (7768112 7869144)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 211754319
          :relative 1.4417150436064332
        )
        :calibrates (6318131 8997935)
      ))
    :"jpamb.cases.Simple.divideZeroByZero:(II)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 235856634
          :relative 1.4766382961810458
        )
        :calibrates (9067225 6674046)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 226917606
          :relative 1.5165111490779866
        )
        :calibrates (7400876 6415274)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" maybe
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 309504520
          :relative 1.54802169254862
        )
        :calibrates (8600304 8925393)
      ))
    :"jpamb.cases.Simple.doNothing:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 203245152
          :relative 1.3848969458605431
        )
        :calibrates (10261206 6494134)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 295455278
          :relative 1.5080888160582877
        )
        :calibrates (6825709 11515710)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 327937548
          :relative 1.4105179965214825
        )
        :calibrates (8401102 17084984)
      ))
    :"jpamb.cases.Simple.earlyReturn:()I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 198125383
          :relative 1.4775253395731063
        )
        :calibrates (6968549 6227526)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 203629993
          :relative 1.3991670243704393
        )
        :calibrates (8058558 8185881)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 332705760
          :relative 1.5047075156506555
        )
        :calibrates (9870221 10945085)
      ))
    :"jpamb.cases.Simple.justAdd:(II)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 187392458
          :relative 1.470247181127966
        )
        :calibrates (6527892 6164250)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 207704155
          :relative 1.4569920900948772
        )
        :calibrates (7786905 6716938)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 251835530
          :relative 1.4657981058081853
        )
        :calibrates (9257231 7975293)
      ))
    :"jpamb.cases.Simple.justMulitply:(II)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 195167560
          :relative 1.4843662138431593
        )
        :calibrates (6556327 6239590)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 201256878
          :relative 1.4702162434738655
        )
        :calibrates (6184912 7447242)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 223257253
          :relative 1.5184552902131623
        )
        :calibrates (6772237 6760333)
      ))
    :"jpamb.cases.Simple.justReturn:()I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 195457480
          :relative 1.4581424838443016
        )
        :calibrates (6233547 7379013)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 224995819
          :relative 1.463601598427585
        )
        :calibrates (6176507 9297502)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 208590201
          :relative 1.4899704421955213
        )
        :calibrates (6437526 7063086)
      ))
    :"jpamb.cases.Simple.justReturnNothing:()V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 211082247
          :relative 1.470427077572935
        )
        :calibrates (6679295 7611442)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 208123463
          :relative 1.3615307299475874
        )
        :calibrates (11677528 6428380)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" no
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 215815005
          :relative 1.4955229909024987
        )
        :calibrates (6671209 7119565)
      ))
    :"jpamb.cases.Simple.multiError:(Z)I" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 194430974
          :relative 1.473349963330396
        )
        :calibrates (6300654 6774460)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 232805251
          :relative 1.4364175575905478
        )
        :calibrates (6348501 10696821)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" maybe
            :"null pointer" no
            :ok no
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 326794930
          :relative 1.6549434255232738
        )
        :calibrates (6271938 8194509)
      ))
    :"jpamb.cases.Strings.sayHello:(Ljava/lang/String;)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 270902984
          :relative 1.270477028386498
        )
        :calibrates (13711521 15353240)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 357233988
          :relative 1.6215904666627903
        )
        :calibrates (8819367 8256875)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" maybe
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 379537852
          :relative 1.4099523507280358
        )
        :calibrates (6614508 22920204)
      ))
    :"jpamb.cases.Tricky.collatz:(I)V" ((analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 356930509
          :relative 1.6013440255333673
        )
        :calibrates (9809325 8066646)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 326164527
          :relative 1.5936446236034776
        )
        :calibrates (7673652 8953662)
      ) (analysis-result
        :response (response
          :predictions (
            :* no
            :"assertion error" maybe
            :"divide by zero" no
            :"null pointer" no
            :ok maybe
            :"out of bounds" no
          )
        )
        :duration (duration
          :absolute 279565320
          :relative 1.4265058168979843
        )
        :calibrates (12235109 8706376)
      ))
  )
)