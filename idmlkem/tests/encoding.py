#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the encoding/decoding of arrays of integers from/into byte arrays

@author       Julien CAM

@date         2024/08/29
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from random import randint

from ..mlkem.encoding import decodeBytesToInts, encodeIntsToBytes

from ..params import C_PARAM_N, C_PARAM_Q, C_PARAM_Q_LEN

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testEncodeThenDecode(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test that the decoding function is the inverse of encoding

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for d in range(1, C_PARAM_Q_LEN + 2):
    m = min(1 << d, C_PARAM_Q)
    for _ in range(50):
      intArray1 = [randint(0, m-1) for _ in range(C_PARAM_N)]
      byteArray = encodeIntsToBytes(d, intArray1)
      intArray2 = decodeBytesToInts(d, byteArray)
      target += 1
      if intArray1 == intArray2:
        nbCorrect += 1
      elif verbose:
        print(f"Failed encoding/decoding with d = {d}:")
        print(f" | intArray1 = {intArray1}")
        print(f" | intArray2 = {intArray2}")
        print(f" | byteArray = {byteArray}")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the encoding/decoding of arrays of integers from/into byte arrays

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = testEncodeThenDecode(verbose)
  if nbCorrect == target:
    print(f"The encoding functions are correct ({target} tests have passed).")
  else:
    print("The encoding functions are not correct:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################