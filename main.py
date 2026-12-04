if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--version']:
        from saiyanpile import __version__
        print(__version__)
    elif len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        from tools.selftest import run
        sys.exit(run(sys.argv[2]))
    else:
        from saiyanpile.gui import main
        main()
