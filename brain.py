from pybrain.datasets            import ClassificationDataSet
from pybrain.tools.shortcuts     import buildNetwork
from pybrain.supervised.trainers import BackpropTrainer
from pybrain.structure.modules   import SoftmaxLayer
from pybrain.tools.xml.networkwriter import NetworkWriter
from pybrain.tools.xml.networkreader import NetworkReader

import config

network = None

def train(liked, disliked):
  global network

  dlen = len(liked[0])
  network = None
  ds = ClassificationDataSet(dlen, nb_classes=2)
  for klass, mels in enumerate([disliked, liked]):
    for mel in mels:
      assert len(mel) == dlen
      ds.addSample(mel, [klass])
  ds._convertToOneOfMany()

  network = buildNetwork(
                         ds.indim,
                         config.CONFIG['training']['hidden_nodes'],
                         ds.outdim,
                         outclass = SoftmaxLayer
                        )
  network.randomize()
  trainer = BackpropTrainer(
                            network,
                            dataset = ds,
                            momentum = config.CONFIG['training']['momentum'],
                            learningrate = config.CONFIG['training']['learning_rate'],
                            verbose = config.CONFIG['training']['verbose'],
                            weightdecay = config.CONFIG['training']['weight_decay']
                           )
  trainer.trainUntilConvergence(maxEpochs=config.CONFIG['training']['max_epochs'])
  NetworkWriter.writeToFile(network, config.CONFIG['paths']['neural_network'])

def activate(i):
  return network.activate(i)

def load():
  global network
  if network is None:
    network = NetworkReader.readFrom(config.CONFIG['paths']['neural_network'])
