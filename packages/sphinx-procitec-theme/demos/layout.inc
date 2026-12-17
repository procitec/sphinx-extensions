Recording workflow
==================

Compare the reading width and the space available for the navigation.
Open the second chapter to check the breadcrumbs. You can switch layouts
without leaving that chapter.

.. toctree::
   :maxdepth: 2

   chapter

Choose a session directory
--------------------------

Create one directory for each session. Store the input settings with the
recordings so that you can reproduce a measurement later. When comparing
several sessions, use consistent file names and record the time at which
each session started.

.. code-block:: text

   session-01/
       input.toml
       reference.wav
       sample.wav

Compare sessions
----------------

.. list-table::
   :header-rows: 1

   * - Session
     - Input
     - Rate
     - Channels
     - Duration
     - File
   * - Reference
     - File
     - 48 kHz
     - 2
     - 60 s
     - reference.wav
   * - Measurement
     - Network
     - 48 kHz
     - 2
     - 60 s
     - sample.wav

Check available space
---------------------

Allow enough space for both the original data and the exported samples.
A longer session increases the storage requirement in proportion to its
duration.

.. note::

   On a wide display, switch between **Default** and **Full width** to
   compare the paragraph length and table width.

Review the output
-----------------

Continue to :doc:`chapter` to check the recording. The link remains
available even when the sidebar and chapter navigation are hidden.
