import os
import sys
import glob
from qagen.qagen import *
from qagen import utils

def _generate_one(qa, qa_format_type, seed, nb_questions, nb_answers):
    if qa_format_type == 'many_to_many':
        return qa.generate_many_to_many(nb_questions=nb_questions, nb_answers=nb_answers, seed=seed)
    if qa_format_type == 'many_to_one':
        return qa.generate_many_to_one(nb_questions=nb_questions, seed_output_format=seed)
    if qa_format_type in ('mc', 'MC'):
        return qa.generate_single_qa_MC(nb_answers_choices=nb_answers, seed=seed)
    if qa_format_type in ('single', 'NL+Sympy'):
        return qa.get_single_qa(seed=seed)
    raise ValueError('Unknown qa_format_type: {}'.format(qa_format_type))

def make_qa_to_data_set(path_to_qa, number_examples,qa_format_type, nb_questions=1, nb_answers=5):
    '''
    Generates a data set from a path to qa file.
    The type of q,a are generated according to the qa_format_type of qa's.
    Generates at most number_examples distinct examples.
    A question that throws, or that repeats a pair, is skipped. The loop stops
    after five attempts per requested example so a low-variation question cannot
    spin forever.
    '''
    taxonomy_base = os.path.abspath('../math_taxonomy/')
    classes = utils.get_classes(os.path.join(taxonomy_base, path_to_qa))#get classes declared in file
    if not classes:
        return []
    qa = classes[0]()
    dataset = []
    seen = set()
    attempts = 0
    attempt_limit = max(number_examples, 1) * 5
    while len(dataset) < number_examples and attempts < attempt_limit:
        try:
            pair = _generate_one(qa, qa_format_type, attempts, nb_questions, nb_answers)
        except Exception:
            attempts += 1
            continue
        key = repr(pair)
        attempts += 1
        if key in seen:
            continue
        seen.add(key)
        dataset.append(pair)
    return dataset


def make_subject_to_data_set(path_to_folder,number_examples,qa_format_type, recursive=False, nb_questions=1, nb_answers=5):
    '''
    Generates data sets from a path to a math subject.
    The type of q,a are generated according to the qa_format_type of qa's.
    Generates at most number_examples examples per question file.
    One failing file does not discard the rest of the subject.
    '''
    taxonomy_base = os.path.abspath('../math_taxonomy/')
    folder_path = os.path.join(taxonomy_base, path_to_folder)
    pattern = '**/*.py' if recursive else '*.py'
    filenames = glob.glob(os.path.join(folder_path, pattern), recursive=recursive)
    dataset = []
    for filename in filenames:
        if os.path.basename(filename) == '__init__.py':
            continue
        try:
            file_dataset = make_qa_to_data_set(filename, number_examples, qa_format_type, nb_questions, nb_answers)
        except Exception:
            continue
        dataset.append(file_dataset)
    return dataset


## utils

def make_and_check_dir(path):
    '''
        tries to make dir/file, if it exists already does nothing else creates it.
    '''
    try:
        os.makedirs(path)
    except OSError:
        # uncomment to make it raise an error when path is not a directory
        #if not os.path.isdir(path):
        #    raise
        pass

# old library
# def make_qa_to_data_set(question,answer,assignments,nb_data_points, location,question_fname,answer_fname,file_extension='.txt'):
#     '''
#     Creates a data set file based on question,answer given.
#     Data set files will be saved as location/question_name_id and location/answer_name_id.
#     '''
#     print('in make_qa_to_data_set')
#     for i in range(nb_data_points):
#         print('i ', i)
#         seed = int.from_bytes(os.urandom(4), sys.byteorder) # TODO do we need this?
#         q,a = make_qa_pair(question,answer,assignments,seed)
#         print(q,a)
#         #
#         loc_q = os.path.join(location,question_fname+str(i)+file_extension)
#         loc_a = os.path.join(location,answer_fname+str(i)+file_extension)
#         with open(loc_q,mode='w') as question_file, open(loc_a,mode='w') as answer_file:
#             question_file.write(q)
#             answer_file.write(str(a))
#
#
# def make_qa_to_data_set(question,answer,assignments,nb_data_points, location,question_fname,answer_fname,file_extension='.txt'):
#     '''
#     Creates a data set file based on question,answer given.
#     Data set files will be saved as location/question_name_id and location/answer_name_id.
#     '''
#     print('in make_qa_to_data_set')
#     for i in range(nb_data_points):
#         print('i ', i)
#         seed = int.from_bytes(os.urandom(4), sys.byteorder) # TODO do we need this?
#         q,a = make_qa_pair(question,answer,assignments,seed)
#         print(q,a)
#         #
#         loc_q = os.path.join(location,question_fname+str(i)+file_extension)
#         loc_a = os.path.join(location,answer_fname+str(i)+file_extension)
#         with open(loc_q,mode='w') as question_file, open(loc_a,mode='w') as answer_file:
#             question_file.write(q)
#             answer_file.write(str(a))

if __name__ == "__main__":
    #example of usage
    make_qa_to_data_set('mathematics/algebra/money_question.py', 1, 'many_to_one')    
