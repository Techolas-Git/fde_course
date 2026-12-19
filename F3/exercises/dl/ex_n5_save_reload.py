"""N5 · Save, reload and use a trained model.
TODO 1: run house_api/train_and_save.py from the F3 folder (it saves house_model.joblib).
TODO 2: in this file, load it with joblib.load and predict the price of:
        a 1,200 sq ft, 2-bedroom, 2-bathroom, 10-year-old flat in Aluva, 15 km from the city, Unfurnished.
TODO 3: load it TWICE and check both copies give the same answer.
PyTorch version (Colab): torch.save(model.state_dict(), "m.pt"), then model.load_state_dict(torch.load("m.pt"))."""
