
import {
  ClipboardList,
  FileText,
  Trash2,
  Lightbulb,
} from 'lucide-react'

const MAX_LENGTH = 10000

const REGISTRATION_EXAMPLE = `1. Student Name must contain 3 to 50 characters.
2. Email must follow a valid email format.
3. Age must be between 18 and 60.
4. Department selection is mandatory.
5. Gender selection is mandatory.
6. Terms and conditions must be accepted.
7. Valid registration must display "Registration successful" in #message.
8. Invalid registration must not display the success message.
9. The disabled button must remain disabled.
10. The success message must be hidden initially.`

function RequirementsEditor({
  requirements = '',
  onChange,
  disabled = false,
  websiteUrl = '',
}) {

  const isRegistrationDemo =
    websiteUrl ===
    'http://127.0.0.1:8000/registration.html'

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <ClipboardList size={24} />
        </div>

        <div>

          <h2 className="text-xl font-semibold">
            Business Requirements
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Define expected application behaviour.
          </p>

        </div>

      </div>

      <label
        htmlFor="business-requirements"
        className="mb-3 mt-6 block text-sm font-medium"
      >
        Functional Requirements
      </label>

      <textarea
        id="business-requirements"
        value={requirements}
        disabled={disabled}
        maxLength={MAX_LENGTH}
        onChange={(event) =>
          onChange(event.target.value)
        }
        rows={10}
        placeholder="Enter functional requirements, validation rules and expected behaviour..."
        className="w-full resize-y rounded-xl border border-border bg-sidebar p-4 text-sm leading-relaxed outline-none focus:border-brand"
      />

      <div className="mt-3 flex flex-wrap items-center justify-between gap-3">

        <p className="text-xs text-text-secondary">
          {requirements.length.toLocaleString()}
          {' / '}
          {MAX_LENGTH.toLocaleString()}
          {' characters'}
        </p>

        <button
          type="button"
          disabled={
            disabled || !requirements.length
          }
          onClick={() => onChange('')}
          className="flex items-center gap-2 text-xs text-text-secondary hover:text-danger"
        >
          <Trash2 size={15} />
          Clear Requirements
        </button>

      </div>

      {isRegistrationDemo && (

        <button
          type="button"
          disabled={disabled}
          onClick={() =>
            onChange(REGISTRATION_EXAMPLE)
          }
          className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl border border-brand/30 bg-brand/10 px-4 py-3 text-sm text-brand-light hover:bg-brand/20"
        >

          <FileText size={18} />

          Load Registration Example

        </button>

      )}

      <div className="mt-5 rounded-xl border border-border bg-sidebar p-4">

        <h3 className="flex items-center gap-2 text-sm font-semibold text-brand-light">

          <Lightbulb size={18} />

          Requirement Writing Tips

        </h3>

        <ul className="mt-3 space-y-2 text-xs leading-relaxed text-text-secondary">

          <li>
            • Specify minimum and maximum values.
          </li>

          <li>
            • Describe mandatory and optional fields.
          </li>

          <li>
            • Include expected success and error messages.
          </li>

          <li>
            • Define valid and invalid input behaviour.
          </li>

          <li>
            • Avoid passwords, API keys and confidential information.
          </li>

        </ul>

      </div>

    </section>

  )

}

export default RequirementsEditor
