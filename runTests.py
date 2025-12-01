#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
@brief        Run all the available tests

@author       Julien CAM

@date         2024/10/22
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

import sys

from idmlkem.tests.binary import main as testBinary
from idmlkem.tests.compression import main as testCompression
from idmlkem.tests.encoding import main as testEncoding
from idmlkem.tests.hashing import main as testHashing
from idmlkem.tests.matrices import main as testMatrices
from idmlkem.tests.polynomials import main as testPolynomials
from idmlkem.tests.randomness import main as testRandomness

from idmlkem.tests.mntru import main as testMntru
from idmlkem.tests.pke import main as testPke

from idmlkem.tests.idmlkem import main as testIdmlkem

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def main(
) -> int:
  status = 0
  # Component modules
  status += testBinary()
  status += testCompression()
  status += testEncoding()
  status += testHashing()
  status += testMatrices()
  status += testPolynomials()
  status += testRandomness()
  print() # Component schemes
  status += testMntru()
  status += testPke()
  print() # Main scheme
  status += testIdmlkem()

  return status

if "__main__" == __name__:
  sys.exit(main())

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################