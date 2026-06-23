from graph import app

pdf_path = "data/sample_contract.pdf"


result = app.invoke({"pdf_path": pdf_path})
print(result)
# print(app.get_graph().draw_ascii())
print(app.get_graph().draw_mermaid())

