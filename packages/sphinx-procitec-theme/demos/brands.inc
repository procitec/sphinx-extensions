Recording a signal
==================

This sample manual walks through a local recording session. Switch between
PROCITEC and go2signals above to compare the two logos on the same page.

Select an input
---------------

Open **Settings** and select **Network**. Enter the port used by your sender,
then check that the preview shows incoming data.

.. code-block:: toml

   [input]
   protocol = "udp"
   port = 5000

Save a recording
----------------

#. Select an empty output directory.
#. Enter a duration of 60 seconds.
#. Select **Record** and wait for the progress indicator to finish.

.. note::

   Keep the output directory open to inspect the recording and its metadata.
