#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the compression/decompression of integers to/from a fixed number of bits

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

from ..mlkem.compression import compress, decompress

from ..params import C_PARAM_Q, C_PARAM_DU, C_PARAM_DV

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testProperty1(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Check the property 1 from FIPS203: Compress(d, Decompress(d,y)) = y

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for d in [C_PARAM_DU, C_PARAM_DV]:
    ly  = list(range(C_PARAM_Q))
    lx  = decompress(d, ly)
    lyy = compress(d, lx)
    for y, x, yy in zip(ly, lx, lyy):
      target += 1
      if y == yy:
        nbCorrect += 1
      elif verbose:
        print(f"With d = {d}, {y} -Decompress-> {x} -Compress-> {yy}")
  return (nbCorrect, target)

def testProperty2(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Check the property 2 from FIPS203: |[Decompress(d, Compress(d,x)) - x] % q| < round(q/2^(d+1))

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for d in [C_PARAM_DU, C_PARAM_DV]:
    bound = int(round(C_PARAM_Q / (1 << (d+1))))
    lx  = list(range(C_PARAM_Q))
    ly  = compress(d, lx)
    lxx = decompress(d, ly)
    for x, y, xx in zip(lx, ly, lxx):
      error = (xx - x) % C_PARAM_Q
      # Absolute value modulo C_PARAM_Q
      if error > C_PARAM_Q // 2:
        error = C_PARAM_Q - error
      target += 1
      if error <= bound:
        nbCorrect += 1
      elif verbose:
        print(f"With d = {d}, {x} -Compress-> {y} -Decompress-> {xx} ; Error = {error} >= {bound}")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the compression/decompression of integers to/from a fixed number of bits

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = 0, 0
  t1, t2 = testProperty1(verbose)
  nbCorrect += t1
  target    += t2
  t1, t2 = testProperty2(verbose)
  nbCorrect += t1
  target    += t2
  # Results
  if nbCorrect == target:
    print(f"The compression/decompression is correct ({target} tests have passed).")
  else:
    print("The compression/decompression is not correct:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################