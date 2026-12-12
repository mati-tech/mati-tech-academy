---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a complete deep-learning project from data to deployment
  - Show the course outcomes in a final quiz
skills: [neural-network-fundamentals, pytorch-training, computer-vision-dl, sequence-models-transformers, responsible-ml]
sources:
  - title: "Dive into Deep Learning"
    url: https://d2l.ai/
  - title: "Andrej Karpathy: A Recipe for Training Neural Networks"
    url: https://karpathy.github.io/2019/04/25/recipe/
---

## You've reached the end

You started with a single neuron. Now you can build and train networks in PyTorch, make them generalise, classify images with CNNs and transfer learning, work with text using embeddings and transformers, and evaluate, deploy and document models responsibly. This lesson reviews the course with one project plan; the final quiz checks the ideas, and the capstone puts them into practice.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain neurons, layers, activations, forward pass, loss and backpropagation; train a network from scratch in NumPy |
| 2. PyTorch | Use tensors and autograd; write `nn.Module`s and training loops; use datasets, data loaders and GPUs |
| 3. Training well | Spot overfitting; use weight decay, dropout, augmentation and early stopping; pick optimisers and learning rates; debug training |
| 4. Vision | Explain convolutions; train an image classifier; use transfer learning |
| 5. Sequences | Tokenise and embed text; explain attention and transformers; fine-tune pretrained models; choose between prompting, fine-tuning and LoRA |
| 6. Production | Evaluate on slices; save, export, quantise and serve models; monitor; document with model cards; manage risks |

## The whole picture in one plan

A cooperative wants a phone app that recognises 5 maize leaf diseases from photos.

1. **Define success:** recall per disease of at least 85% on photos from farms not in training; runs offline on a mid-range phone in under 300 ms.
2. **Data:** collect photos from many farms, phones, seasons and lighting; label with agronomists; split **by farm** into train/validation/test.
3. **Baseline:** pretrained MobileNetV3 or EfficientNet, frozen backbone, new head.
4. **Train well:** label-safe augmentation, AdamW, fine-tune with a small learning rate, early stopping on validation recall; overfit a tiny batch first as a sanity check.
5. **Evaluate:** confusion matrix, recall per disease and per region, look at errors, test once.
6. **Ship:** quantise to int8, export to a mobile runtime, check outputs match, show confidence and "not sure, ask an expert" below a threshold.
7. **Operate and document:** model card; collect feedback photos; monitor drift by season; retrain and compare on the same test set before releasing.

## Where to go next

- **MLOps:** experiment tracking, pipelines and model monitoring at scale.
- **Natural language processing** or **computer vision** in depth.
- **Large language model applications:** RAG, agents and evaluation.
- **Mathematics for ML**, if you want the theory behind optimisers and attention.

## Common mistakes to avoid from now on

- Evaluating on data that leaked from training (same patient, farm or session).
- Large learning rates for fine-tuning.
- Different preprocessing in serving and training.
- Only overall metrics; no monitoring after launch.

## Try it

Write a one-page plan like the one above for a problem in your own community (text, images or audio). Include the success measure, data split, baseline model, evaluation slices and one risk with its mitigation.

## Summary

- Deep learning = differentiable models + data + gradient descent, made practical by PyTorch, GPUs and pretrained models.
- Good results come from good data, honest splits, sanity checks, small careful steps, and evaluation that reflects real use.
- Responsible deployment means slice metrics, documentation, human oversight and monitoring.

## Key terms

- **Baseline:** A simple first model to compare improvements against.
- **Model lifecycle:** Data, training, evaluation, deployment, monitoring and retraining.
