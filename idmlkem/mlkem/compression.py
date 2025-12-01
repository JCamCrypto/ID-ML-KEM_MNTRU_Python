#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mlkem

@brief        Compression/decompression of integers to/from a fixed number of bits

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

from ..params import C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def compress(
  d                     : int,
  intArray              : list[int]
) -> list[int]:
  """
  Compress integers modulo C_PARAM_Q into a given number of bits

  @ref    FIPS 203, Relation (4.7)

  @param  d             [in]  (int)       The number of bits to use for the compressed value
  @param  intArray      [in]  (list[int]) An array of the integers that must be compressed

  @return An array containing the compressed values
  """
  # Compress_q(x, d) = round[(2^d / q) * x]
  # round(z) = int(z + 1/2)
  return [int((1 << d) / C_PARAM_Q * x + 1/2) for x in intArray]

def decompress(
  d                     : int,
  intArray              : list[int]
) -> list[int]:
  """
  Decompress integers on a given number of bits to integers modulo C_PARAM_Q

  @ref    FIPS 203, Relation (4.8)

  @param  d             [in]  (int)       The number of bits used by the compressed value
  @param  intArray      [in]  (list[int]) The array of the integers that must be decompressed

  @return An array containing the decompressed values
  """
  # Decompress_q(x, d) = round[(q / 2^d) * x]
  # round(z) = int(z + 1/2)
  return [int(C_PARAM_Q / (1 << d) * x + 1/2) for x in intArray]

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################