#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the functions related to the Module-NTRU trapdoor

@author       Julien CAM

@date         2025/07/28
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from random import randint
from sage.all import PolynomialRing, ZZ
from sage.all import matrix, vector

from ..modfalcon.mntru import solveMNTRUEquation, solveNTRUEquation

from ..params import C_PARAM_K, C_PARAM_N, C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testSolveMNTRUEquation(
  polyQuotRing,
  verbose               : bool    = False
) -> int:
  """
  Test the solver of MNTRU equations

  @param  polyQuotRing  [in]  ()          The SageMath polynomial ring
  @option verbose       [in]  (bool)      Whether to print information about the tests

  @return The number of correct tests and the total number of tests
  """
  if verbose:
    print("Testing solveMNTRUEquation...")
  nbCorrect, target = 0, 10
  for _ in range(target):
    # Generate random inputs
    f = [                                   # Generate a random matrix of size C_PARAM_K x C_PARAM_K
      [                                     # Generate a random vector of size C_PARAM_K
        [                                   # Generate a random polynomial of degree C_PARAM_N - 1
          randint(-10, 10)
          for _ in range(C_PARAM_N)
        ]
        for _ in range(C_PARAM_K)
      ]
      for _ in range(C_PARAM_K)
    ]
    g = [[randint(-10, 10) for _ in range(C_PARAM_N)] for _ in range(C_PARAM_K)]
    # Solve the MNTRU equation: det(f) * G - transpose(g) * Adj(f) * F = q [X^n + 1]
    try:
      bigF, bigG = solveMNTRUEquation(f, g)
      # Check the solution with SageMath
      ff    = matrix(polyQuotRing, f)
      gg    = vector(polyQuotRing, g)
      bigFF = vector(polyQuotRing, bigF)
      bigGG = polyQuotRing(bigG)
      right = ff.det() * bigGG - gg * ff.adjugate() * bigFF
      if polyQuotRing(C_PARAM_Q) == right:
        nbCorrect += 1
        if verbose:
          print(" |", "\033[92m", "A correct solution has been found.", "\033[0m")
      elif verbose:
        print(" |", "\033[91m", "A wrong solution has been computed.", "\033[0m")
    except ValueError:
      nbCorrect += 1
      if verbose:
        print(" |", "\033[94m", "No solution has been found...", "\033[0m")
  return (nbCorrect, target)

def testSolveNTRUEquation(
  polyQuotRing,
  verbose               : bool    = False
) -> int:
  """
  Test the solver of NTRU equations

  @param  polyQuotRing  [in]  ()          The SageMath polynomial ring
  @option verbose       [in]  (bool)      Whether to print information about the tests

  @return The number of correct tests and the total number of tests
  """
  if verbose:
    print("Testing solveNTRUEquation...")
  nbCorrect, target = 0, 10
  for _ in range(target):
    # Generate random polynomials
    f = [randint(-10, 10) for _ in range(C_PARAM_N)]
    g = [randint(-10, 10) for _ in range(C_PARAM_N)]
    # Solve the NTRU equation
    try:
      bigF, bigG = solveNTRUEquation(f, g)
      # Check the solution with SageMath
      right = polyQuotRing(f) * polyQuotRing(bigG) - polyQuotRing(g) * polyQuotRing(bigF)
      if polyQuotRing(C_PARAM_Q) == right:
        nbCorrect += 1
        if verbose:
          print(" |", "\033[92m", "A correct solution has been found.", "\033[0m")
      elif verbose:
        print(" |", "\033[91m", "A wrong solution has been computed.", "\033[0m")
    except ValueError:
      nbCorrect += 1
      if verbose:
        print(" |", "\033[94m", "No solution has been found...", "\033[0m")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the functions related to the Module-NTRU trapdoor

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  polyRing      = PolynomialRing(ZZ, 'Y')
  polyQuotRing  = polyRing.quotient(polyRing.gen()**C_PARAM_N + 1, 'X')
  nbCorrect, target = 0, 0
  t1, t2 = testSolveNTRUEquation(polyQuotRing, verbose)
  nbCorrect += t1
  target += t2
  t1, t2 = testSolveMNTRUEquation(polyQuotRing, verbose)
  nbCorrect += t1
  target += t2
  # Results
  if nbCorrect == target:
    print("The functions related to Module-NTRU trapdoors are correct",
          f"({target} tests have passed).")
  else:
    print("The functions related to Module-NTRU trapdoors are not correct:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################