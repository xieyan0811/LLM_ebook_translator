"""
EBook Translator - Command Line Entry Point
"""
import argparse
import sys
import os

if __name__ == '__main__':
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

from ebook_translator.config import Config
from ebook_translator.translator import EBookTranslator


def main():
    parser = argparse.ArgumentParser(
        description='EBook Translation Tool - Translate EPUB e-books using LLM (e.g., GPT-4o-mini)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test mode only, calculate token count and cost
  python translate.py -i book.epub --test
  
  # Translate EPUB file
  python translate.py -i book.epub -o book_zh.epub
  
  # Translate with custom configuration
  python translate.py -i book.epub -o book_zh.epub --block-size 2048 --debug
  
  # Translate from scratch (ignore previous progress)
  python translate.py -i book.epub -o book_zh.epub --no-resume
  
  # Translate to other languages
  python translate.py -i book.epub -o book_es.epub --target-lang "Spanish"
        """
    )
    
    parser.add_argument('-i', '--input', required=True, help='Input EPUB file path')
    parser.add_argument('-o', '--output', help='Output EPUB file path (default: input_filename_zh.epub)')
    
    parser.add_argument('--block-size', type=int, default=4096, 
                       help='Token block size for each translation (default: 4096)')
    parser.add_argument('--target-lang', default='Chinese',
                       help='Target language (default: Chinese)')
    parser.add_argument('--test', action='store_true',
                       help='Test mode only, calculate token count and cost without translation')
    parser.add_argument('--debug', action='store_true',
                       help='Output debug information')
    parser.add_argument('--no-resume', action='store_true',
                       help='Do not use resume, start translation from scratch')
    
    parser.add_argument('--api-key', help='OpenAI API Key (override environment variable)')
    parser.add_argument('--api-base', help='API endpoint URL (override environment variable)')
    parser.add_argument('--model', help='Model name (override environment variable)')
    parser.add_argument('--env-file', help='Path to .env file')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f'Error: Input file does not exist: {args.input}', file=sys.stderr)
        return 1
    
    if not args.input.endswith('.epub'):
        print(f'Warning: Input file may not be in EPUB format: {args.input}')
    
    if not args.output:
        base_name = args.input.rsplit('.epub', 1)[0]
        args.output = f'{base_name}_zh.epub'
    
    try:
        config = Config(env_file=args.env_file)
        
        if args.api_key:
            config.api_key = args.api_key
        if args.api_base:
            config.api_base = args.api_base
        if args.model:
            config.model_name = args.model
        
        print("=" * 60)
        config.display()
        print("=" * 60)
        print()
        
        translator = EBookTranslator(**config.get_translator_params())
        
        result = translator.translate(
            input_path=args.input,
            output_path=args.output,
            block_size=args.block_size,
            test=args.test,
            debug=args.debug,
            resume=not args.no_resume,
            dst_lang=args.target_lang
        )
        
        print("\n" + "=" * 60)
        print("Processing completed!")
        print(f"Chapters: {result['chapters']}")
        print(f"Total tokens: {result['tokens']}")
        print(f"Estimated cost: ${result['cost']:.3f}")
        if 'completed' in result:
            print(f"Completed chapters: {result['completed']}")
        if 'error' in result:
            print(f"Error: {result['error']}")
            return 1
        print("=" * 60)
        
        return 0
        
    except ValueError as e:
        print(f'Configuration error: {e}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\n\nUser interrupted', file=sys.stderr)
        return 130
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
