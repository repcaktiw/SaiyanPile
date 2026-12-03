if __name__ == '__main__':
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        from tools.selftest import run
        sys.exit(run(sys.argv[2]))
    else:
        from saiyanpile.gui import main
        main()
