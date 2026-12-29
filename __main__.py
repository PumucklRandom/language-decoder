from frontend import interface

# from multiprocessing import freeze_support


def main() -> None:
    # freeze_support()
    interface.build()
    interface.run()


main()
