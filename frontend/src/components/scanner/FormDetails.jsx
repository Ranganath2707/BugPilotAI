
import { ClipboardList } from 'lucide-react'

function FormDetails({ forms = [] }) {
  return (
    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <ClipboardList size={24} />
        </div>

        <div>
          <h2 className="text-lg font-semibold">
            Detected Forms
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Form structure and required controls.
          </p>
        </div>

      </div>

      {forms.length === 0 && (
        <p className="py-10 text-center text-sm text-text-secondary">
          No HTML forms detected.
        </p>
      )}

      <div className="mt-5 space-y-4">

        {forms.map((form, index) => (
          <details
            key={form.form_reference || index}
            className="rounded-xl border border-border bg-sidebar p-4"
          >

            <summary className="cursor-pointer font-medium text-brand-light">
              {form.form_reference || `Form ${index + 1}`}
              {' — '}
              {form.id || form.name || 'Unnamed form'}
            </summary>

            <div className="mt-4 grid grid-cols-2 gap-3">

              {[
                ['Method', form.method?.toUpperCase()],
                ['Total Controls', form.total_controls],
                ['Required Fields', form.required_fields],
                [
                  'No Validate',
                  form.no_validate === true
                    ? 'Yes'
                    : form.no_validate === false
                      ? 'No'
                      : 'Unknown',
                ],
              ].map(([label, value]) => (
                <div
                  key={label}
                  className="rounded-lg bg-panel p-3"
                >
                  <p className="text-xs text-text-secondary">
                    {label}
                  </p>

                  <p className="mt-2 text-sm font-semibold">
                    {value ?? '—'}
                  </p>
                </div>
              ))}

            </div>

            <div className="mt-4 overflow-x-auto">

              <table className="w-full text-left text-xs">

                <thead className="text-text-secondary">
                  <tr>
                    <th className="p-3">Field ID</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Required</th>
                  </tr>
                </thead>

                <tbody>

                  {(form.fields || []).map(
                    (field, fieldIndex) => (
                      <tr
                        key={fieldIndex}
                        className="border-t border-border"
                      >
                        <td className="p-3 text-brand-light">
                          {field.id || field.name || '—'}
                        </td>

                        <td className="p-3">
                          {field.type || '—'}
                        </td>

                        <td className="p-3">
                          {field.required === true
                            ? 'Yes'
                            : field.required === false
                              ? 'No'
                              : 'Unknown'}
                        </td>
                      </tr>
                    )
                  )}

                </tbody>

              </table>

            </div>

          </details>
        ))}

      </div>

    </section>
  )
}

export default FormDetails
