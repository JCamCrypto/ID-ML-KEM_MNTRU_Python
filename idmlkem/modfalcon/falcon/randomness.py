#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.modfalcon.falcon

@brief        Pseudo-randomness and randomness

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

from math import exp, sqrt
from random import randint, random

from .matrices import computeGramSchmidt

from ...params import C_PARAM_N, C_PARAM_N_LOG

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def sampleGaussianInteger(
  center                : float,
  stdDev                : float
) -> int:
  """
  Sample an integer from a discrete Gaussian distribution with the desired parameters

  @param  center        [in]  (float)     The center of the discrete Gaussian distribution
  @param  stdDev        [in]  (float)     The standard deviation of the Gaussian distribution

  @return An integer sampled from the appropriate distribution
  """
  # Limit the sampled range to [center-log(n)*stdDev, center+log(n)*stdDev]
  # The log(n) factor comes from GPV08
  boundMin = center - C_PARAM_N_LOG * stdDev
  boundMin = int(boundMin) if (boundMin == int(boundMin)) else int(boundMin) - 1
  boundMax = center + C_PARAM_N_LOG * stdDev
  boundMax = int(boundMax) if (boundMax == int(boundMax)) else int(boundMax) + 1
  # The normalization factor of the Gaussian density function
  normalizationFactor = 0
  for x in range(boundMin, boundMax + 1):
    normalizationFactor += exp(-((x - center) / stdDev)**2 / 2)
  normalizationFactor = 1 / normalizationFactor
  # Sample an integer x from the Gaussian distribution by rejection sampling:
  # - Sample an integer x
  # - Evaluate the Gaussian density function f on x
  # - Sample a real y between 0 and 1
  # - Output x if y < f(x) and restart otherwise
  fx = 0
  y = 1
  while y > fx:
    x = randint(boundMin, boundMax)
    fx = exp(-((x - center) / stdDev)**2 / 2) * normalizationFactor
    y = random()
  return x

def sampleGaussianLatticeVector(
  latticeBasis          : list[list[int]],
  center                : list[int],
  stdDev                : float,
  latticeBasisGS        : list[list[float]] = None
) -> list[int]:
  """
  Sample a vector from a discrete Gaussian distribution with the desired parameters over a lattice

  @param  latticeBasis  [in]  (list[list[int]])   A basis of the lattice (the shorter the better)
  @param  center        [in]  (list[int])         The center of the distribution
  @param  stdDev        [in]  (float)             The standard deviation of the distribution
  @option latticeBasisGS[in]  (list[list[float]]) The Gram-Schmidt orthogonalization of latticeBasis

  @return A lattice vector sampled from the appropriate distribution
  """
  if None is latticeBasisGS:
    latticeBasisGS = computeGramSchmidt(latticeBasis)
  # A working vector c is initialized to the center of the Gaussian distribution
  c = center.copy()
  # Subtract lattice vectors from c to get it smaller
  for basisVector, basisVectorGS in zip(latticeBasis[::-1], latticeBasisGS[::-1]):
    # Compute cc = <c, basisVectorGS> / <basisVectorGS, basisVectorGS>
    numerator, denominator = 0, 0
    for a, b in zip(c, basisVectorGS):
      numerator += a * b
      denominator += b * b
    cc = numerator / denominator
    # Normalize the standard deviation according to the length of the Gram-Schmidt vector
    sigma = stdDev / sqrt(denominator)
    # Subtract a multiple of the basis vector to c
    z = sampleGaussianInteger(cc, sigma)
    c = [x - z * y for x, y in zip(c, basisVector)]
  # c is now a small vector such that center - c is a lattice element
  # So center - c is a lattice element that is close to center
  return [a - b for a, b in zip(center, c)]

def samplePolyCGD(
  sigma                 : float
) -> list[int]:
  """
  Sample a polynomial with coefficients sampled from a centered Gaussian distribution

  @ref    Falcon v1.2, Algorithm 5

  @param  sigma         [in]  (float)     The standard deviation of the Gaussian distribution

  @return A polynomial whose coefficients are sampled from Gaussian(ZZ, 0, sigma)
  """
  return [sampleGaussianInteger(0, sigma) for _ in range(C_PARAM_N)]

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################