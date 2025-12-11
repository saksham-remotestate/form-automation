# import openpyxl
# # import json


# def load_evisa_excel(path: str):

#     wb = openpyxl.load_workbook(path)

#     ws = wb["PersonalInfo"]

#     header = [cell.value for cell in ws[1]]

#     values = [cell.value for cell in ws[2]]

#     personal_info_row = dict(zip(header, values))

#     ws2 = wb["Companions"]

#     comp_header = [c.value for c in ws2[1]]
#     companions = []

#     for row in ws2.iter_rows(min_row=2, values_only=True):
#         if all(v is None for v in row):
#             continue
#         companions.append(dict(zip(comp_header, row)))

#     data = {
#         "step_1_citizenship": {
#             "citizenship": personal_info_row["citizenship"],
#             "travel_document_type": personal_info_row["travel_document_type"],
#             "purpose_of_visit": personal_info_row["purpose_of_visit"],
#             "insurance": bool(personal_info_row["insurance"]),
#             "residence_permit": {
#                 "enabled": str(personal_info_row["residence_permit_enabled"]).lower(),
#                 "country": personal_info_row["residence_permit_country"] or ""
#             }
#         },
#         "step_2_travel_information": {
#             "arrival_date": personal_info_row["arrival_date"]
#         },
#         "step_4_personal_information": {
#             "first_name": personal_info_row["first_name"],
#             "surname": personal_info_row["surname"],
#             "date_of_birth": personal_info_row["date_of_birth"],
#             "sex": personal_info_row["sex"],
#             "email": personal_info_row["email"],
#             "travel_document_number": personal_info_row["travel_document_number"],
#             "expiry_date": personal_info_row["expiry_date"],
#             "representative": {
#                 "enabled": bool(personal_info_row["representative_enabled"]),
#                 "relationship": personal_info_row["representative_relationship"],
#                 "first_name": personal_info_row["representative_first_name"],
#                 "surname": personal_info_row["representative_surname"],
#                 "travel_document_number": personal_info_row["representative_travel_document_number"]
#             },
#             "companion": {
#                 "enabled": bool(personal_info_row["companions_enabled"]),
#                 "people": companions
#             },
#             "uploads": {
#                 "photo_path": personal_info_row["uploads_photo_path"],
#                 "passport_pdf_path": personal_info_row["uploads_passport_pdf_path"]
#             }
#         }
#     }

#     return data


# # json_data = load_evisa_excel("evisa_template_v2.xlsx")
# # print(json.dumps(json_data, indent=2))


import openpyxl
# import json


def load_evisa_excel(path: str):

    wb = openpyxl.load_workbook(path)

    # Load main applicants from PersonalInfo sheet
    ws = wb["PersonalInfo"]

    # Get headers from first row
    header = [cell.value for cell in ws[1]]

    # Process all main applicants (rows 2 onwards)
    main_applicants = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row):
            continue
        applicant_data = dict(zip(header, row))
        main_applicants.append(applicant_data)

    # Load companions from Companions sheet
    ws2 = wb["Companions"]
    comp_header = [c.value for c in ws2[1]]
    companions_by_applicant = {}

    for row in ws2.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row):
            continue
        companion_data = dict(zip(comp_header, row))
        main_applicant_user_id = companion_data["main_applicant_user_id"]

        if main_applicant_user_id not in companions_by_applicant:
            companions_by_applicant[main_applicant_user_id] = []

        companions_by_applicant[main_applicant_user_id].append(companion_data)

    # Build the final data structure
    data = {"users": []}

    for applicant in main_applicants:
        user_id = applicant["user_id"]

        # Get companions for this applicant
        companions = companions_by_applicant.get(user_id, [])

        # Remove companion-specific fields from the companion objects
        clean_companions = []
        for comp in companions:
            clean_comp = {
                "relationship": comp["relationship"],
                "first_name": comp["first_name"],
                "surname": comp["surname"],
                "travel_document_number": comp["travel_document_number"]
            }
            clean_companions.append(clean_comp)

        user_data = {
            "user_id": user_id,
            "step_1_citizenship": {
                "citizenship": applicant["citizenship"],
                "travel_document_type": applicant["travel_document_type"],
                "purpose_of_visit": applicant["purpose_of_visit"],
                "insurance": bool(applicant["insurance"]),
                "residence_permit": {
                    "enabled": str(applicant["residence_permit_enabled"]).lower(),
                    "country": applicant["residence_permit_country"] or ""
                }
            },
            "step_2_travel_information": {
                "arrival_date": applicant["arrival_date"]
            },
            "step_4_personal_information": {
                "first_name": applicant["first_name"],
                "surname": applicant["surname"],
                "date_of_birth": applicant["date_of_birth"],
                "sex": applicant["sex"],
                "email": applicant["email"],
                "travel_document_number": applicant["travel_document_number"],
                "expiry_date": applicant["expiry_date"],
                "representative": {
                    "enabled": bool(applicant["representative_enabled"]),
                    "relationship": applicant["representative_relationship"],
                    "first_name": applicant["representative_first_name"],
                    "surname": applicant["representative_surname"],
                    "travel_document_number": applicant["representative_travel_document_number"]
                },
                "companion": {
                    "enabled": bool(applicant["companions_enabled"]),
                    "people": clean_companions
                },
                "uploads": {
                    "photo_path": applicant["uploads_photo_path"],
                    "passport_pdf_path": applicant["uploads_passport_pdf_path"]
                }
            }
        }

        data["users"].append(user_data)

    return data


# json_data = load_evisa_excel("evisa_template_v2.xlsx")
# print(json.dumps(json_data, indent=2))
