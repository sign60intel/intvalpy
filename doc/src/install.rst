Installation
============

.. highlight: shell

The most convenient way to install this library is to use the pip command::

    pip install --upgrade pip
    pip install intvalpy

Visualization is provided by a separate optional layer. The computational core
does not require matplotlib; install the ``viz`` extra to use ``intvalpy.viz``::

    pip install "intvalpy[viz]"


Installation from Source
------------------------

You can either download the sources from PyPI_ or clone the repository hosted on GitHub_::
  
    git clone https://github.com/AndrosovAS/intvalpy.git
    cd intvalpy
    python setup.py build_ext --inplace
    python install .

.. _GitHub: https://github.com/AndrosovAS/intvalpy
.. _PyPI: http://pypi.python.org/pypi/intvalpy/
