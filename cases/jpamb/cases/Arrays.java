package jpamb.cases;

import static jpamb.utils.Tag.TagType.*;

import jpamb.utils.*;

public class Arrays {

  @Case("(-1) -> ok")
  @Case("(0) -> ok")
  @Case("(4) -> ok")
  @Case("(5) -> ok")
  @Tag({ARRAY})
  public static int safeExample(int input) {
    int[] values = new int[5];
    if (input >= 0 && input < values.length) {
      return values[input];
    }
    return 0;
  }

  @Case("(-1) -> ok")
  @Case("(0) -> ok")
  @Case("(4) -> ok")
  @Case("(5) -> out of bounds")
  @Case("(6) -> ok")
  @Tag({ARRAY})
  public static int unsafeExample(int input) {
    int[] values = new int[5];
    if (input >= 0 && input <= values.length) {
      return values[input];
    }
    return 0;
  }

  @Case("() -> out of bounds")
  @Tag({ARRAY})
  public static void arrayOutOfBounds() {
    int array[] = {0, 0};
    array[3] = 0;
  }

  @Case("() -> ok")
  @Tag({ARRAY})
  public static void arrayInBounds() {
    int array[] = {0, 0};
    array[1] = 1;
  }

  @Case("() -> ok")
  @Tag({ARRAY})
  public static void arrayLength() {
    int array[] = {0, 0};
    assert array.length == 2;
  }

  @Case("() -> null pointer")
  @Tag({ARRAY})
  public static void arrayIsNull() {
    int array[] = null;
    array[1] = 10;
  }

  @Case("() -> null pointer")
  @Tag({ARRAY})
  public static void arrayIsNullLength() {
    int array[] = null;
    assert array.length == 0;
  }

  @Case("(11) -> null pointer")
  @Case("(0) -> out of bounds")
  @Tag({ARRAY})
  public static void arraySometimesNull(int i) {
    int array[] = null;
    if (i < 10) {
      array = new int[] {i};
    }
    array[1] = 10;
  }

  @Case("() -> assertion error")
  @Tag({ARRAY})
  public static void arrayContent() {
    int array[] = {1, 2, 100, -13, 23};
    for (int i = 0; i < array.length; i++) {
      assert array[i] > 0;
    }
  }

  @Case("() -> ok")
  @Tag({ARRAY})
  public static void arrayContentAboveMinus13() {
    int array[] = {1, 2, 100, -13, 23};
    for (int i = 0; i < array.length; i++) {
      assert array[i] >= -13;
    }
  }

  @Case("(3) -> ok")
  @Case("(6) -> assertion error")
  @Tag({ARRAY})
  public static void binarySearch(int x) {
    int arr[] = {2, 3, 4, 10, 40};
    int l = 0, r = arr.length - 1;
    while (l <= r) {
      int m = l + (r - l) / 2;
      if (arr[m] == x) return;
      if (arr[m] < x) l = m + 1;
      else r = m - 1;
    }
    assert false;
  }

  @Case("([I: ]) -> assertion error")
  @Case("([I: 1]) -> ok")
  @Tag({ARRAY})
  public static void arrayNotEmpty(int[] array) {
    assert array.length > 0;
  }

  @Case("([C: 'h','e','l','l','o']) -> ok")
  @Case("([C: 'x']) -> assertion error")
  @Case("([C: ]) -> out of bounds")
  @Tag({ARRAY})
  public static void arraySpellsHello(char[] array) {
    assert array[0] == 'h'
        && array[1] == 'e'
        && array[2] == 'l'
        && array[3] == 'l'
        && array[4] == 'o';
  }

  @Case("([I: 50, 100, 200]) -> ok")
  @Case("([I: ]) -> assertion error")
  @Tag({ARRAY})
  public static void arraySumIsLarge(int[] array) {
    int sum = 0;
    for (int i = 0; i < array.length; i++) {
      sum += array[i];
    }
    assert sum > 300;
  }


  @Case("(-2) -> out of bounds")
  @Case("(-1) -> ok")
  @Case("(1) -> ok")
  @Case("(2) -> out of bounds")
  @Tag({ARRAY})
  public static int varOutOfBounds(int i) {
    int[] array = {10, 20, 30};
    int index = i + 1;
    return array[index];
  }

  @Case("([I: 10, 20, 30, 40, 50], -2) -> out of bounds")
  @Case("([I: 10, 20, 30, 40, 50], -1) -> ok")
  @Case("([I: 10, 20, 30, 40, 50], 0) -> ok")
  @Case("([I: 10, 20, 30, 40, 50], 3) -> ok")
  @Case("([I: 10, 20, 30, 40, 50], 4) -> out of bounds")
  @Tag({ARRAY})
  public static int getElement(int[] array, int input) {
    int index = input + 1;
    return array[index];
  }

  @Case("(-1) -> out of bounds")
  @Case("(0) -> ok")
  @Case("(4) -> ok")
  @Case("(5) -> out of bounds")
  @Tag({ARRAY})
  public static int getElementAtInputIndex(int input) {
    int[] array = {10, 20, 30, 40, 50};
    return array[input];
  }

  @Case("(-1) -> out of bounds")
  @Case("(0) -> ok")
  @Case("(1) -> ok")
  @Case("(2) -> out of bounds")
  @Tag({ARRAY})
  public static int getElementAtDoubledIndex(int input) {
    int[] array = {10, 20, 30};
    int index = input * 2;
    return array[index];
  }

  @Case("(-1) -> ok")
  @Case("(0) -> ok")
  @Case("(2) -> ok")
  @Case("(3) -> ok")
  @Tag({ARRAY})
  public static int safeIndexFromArray(int input) {
    int[] indices = {0, 1, 2};
    int[] values = {10, 20, 30};
    if (input < 0 || input >= indices.length) return 0;
    return values[indices[input]];
  }

  @Case("(-1) -> ok")
  @Case("(0) -> ok")
  @Case("(2) -> out of bounds")
  @Tag({ARRAY})
  public static int unsafeIndexFromArray(int input) {
    int[] indices = {0, 1, 3};
    int[] values = {10, 20, 30};
    if (input < 0 || input >= indices.length) return 0;
    return values[indices[input]];
  }



}
