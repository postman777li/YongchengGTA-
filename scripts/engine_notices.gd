extends SceneTree
# Run with the engine used for the build. Keep the complete licence database.
func _initialize():
	var dir=ProjectSettings.globalize_path("res://../01_reference/licenses")
	DirAccess.make_dir_recursive_absolute(dir)
	var text=FileAccess.open(dir+"/Godot.txt",FileAccess.WRITE)
	text.store_line("Godot Engine "+str(Engine.get_version_info().string))
	text.store_line("https://godotengine.org/license/")
	text.store_line(Engine.get_license_text())
	text.store_line("\nThird party software provided with Godot\n")
	for component in Engine.get_copyright_info():
		text.store_line(component.name)
		for part in component.parts:
			for line in part.copyright:
				text.store_line("    "+line)
			text.store_line("    License: "+part.license)
			for file in part.files:
				text.store_line("        "+file)
		text.store_line("")
	var licenses=Engine.get_license_info()
	for ident in licenses:
		text.store_line("\n---------------------------------------------------------")
		text.store_line(ident+"\n")
		text.store_line(licenses[ident])
	text.close()
	print("Notices ",licenses.size(),", components ",Engine.get_copyright_info().size())
	quit(0)

