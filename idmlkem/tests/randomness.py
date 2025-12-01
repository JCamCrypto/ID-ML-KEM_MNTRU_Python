#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the pseudo-randomness and randomness generation functions

@author       Julien CAM

@date         2024/06/20
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from math import exp, log10

from ..modfalcon.falcon.randomness import samplePolyCGD

from ..params import C_PARAM_N, C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testSamplePolyCGD(
  sigma                 : float   = 10,
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the sampling of a polynomial with Gaussian-distributed coefficients

  @option sigma         [in]  (float)     The standard deviation used for the tests
  @option verbose       [in]  (bool)      Whether to print the incorrect probabilities

  @return The number of correct tests and the total number of tests
  """
  nbTests = 100
  # Sample many polynomials and observe the distribution of the coefficients
  distribution = {}
  for _ in range(nbTests):
    for c in samplePolyCGD(sigma):
      if c > (C_PARAM_Q >> 1):
        c -= C_PARAM_Q
      distribution[c] = distribution.get(c, 0) + 1
  # The normalization factor of the Gaussian density function
  normalizationFactor = 1
  for x in range(1, int(10*sigma) + 1):
    normalizationFactor += 2 * exp(-(x / sigma)**2 / 2)
  normalizationFactor = 1 / normalizationFactor
  # Check that the coefficients follow the expected distribution
  nbCorrect, target = 0, 0
  titleAlreadyPrinted = False
  for x in sorted(list(distribution.keys())):
    expected = exp(-(x / sigma)**2 / 2) * normalizationFactor
    computed = distribution[x] / (nbTests * C_PARAM_N)
    target += 1
    # Check that the computed and expected values are not too far from each other
    minVal, maxVal = min(expected, computed), max(expected, computed)
    if (1 > maxVal) and (minVal > (4 + int(log10(maxVal))) * maxVal / 5):
      nbCorrect += 1
    elif verbose:
      if not titleAlreadyPrinted:
        print("-------------------------------------")
        print("|  x  |   Computed   |   Expected   |")
        print("-------------------------------------")
        titleAlreadyPrinted = True
      print(f"| {x:3d} | {computed:.10f} | {expected:.10f} |")
  if titleAlreadyPrinted:
    print("-------------------------------------")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the pseudo-randomness and randomness generation functions

  @option verbose       [in]  (bool)      Whether to print the incorrect probabilities

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = testSamplePolyCGD(verbose=verbose)
  # Results
  if nbCorrect == target:
    print(f"The randomness generation is correct ({target} tests have passed).")
  else:
    print("The randomness generation is not correct:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################